from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import logging
import os
from dotenv import load_dotenv

# Import our custom modules
from models.database import db, ChatMessage, Alert, User, SuspiciousActivity
from services.ml_analyzer import MLAnalyzer
from services.keyword_detector import KeywordDetector
from services.alert_manager import AlertManager
from config import Config

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)

# Initialize services
ml_analyzer = MLAnalyzer()
keyword_detector = KeywordDetector()
alert_manager = AlertManager()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/chat_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_tables():
    """Create database tables"""
    with app.app_context():
        db.create_all()
        logger.info("Database tables created")

@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

@app.route('/api/chat/send', methods=['POST'])
def send_message():
    """Process incoming chat message"""
    try:
        data = request.get_json()
        
        # Extract message data
        user_id = data.get('user_id')
        username = data.get('username')
        message_content = data.get('message')
        channel = data.get('channel', 'general')
        
        if not all([user_id, username, message_content]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Create chat message record
        chat_message = ChatMessage(
            user_id=user_id,
            username=username,
            message=message_content,
            channel=channel,
            timestamp=datetime.utcnow()
        )
        
        # Analyze message with ML
        analysis_result = ml_analyzer.analyze_message(message_content)
        
        # Check for keywords
        keyword_matches = keyword_detector.detect_keywords(message_content)
        
        # Calculate risk score
        risk_score = calculate_risk_score(analysis_result, keyword_matches)
        
        # Update message with analysis results
        chat_message.sentiment_score = analysis_result.get('sentiment_score', 0)
        chat_message.toxicity_score = analysis_result.get('toxicity_score', 0)
        chat_message.risk_score = risk_score
        chat_message.keywords_detected = json.dumps(keyword_matches)
        
        # Save to database
        db.session.add(chat_message)
        db.session.commit()
        
        # Check if message is suspicious
        if risk_score > 0.7:  # High risk threshold
            handle_suspicious_activity(chat_message, analysis_result, keyword_matches)
        
        # Emit message to connected clients
        socketio.emit('new_message', {
            'id': chat_message.id,
            'user_id': user_id,
            'username': username,
            'message': message_content,
            'channel': channel,
            'timestamp': chat_message.timestamp.isoformat(),
            'risk_score': risk_score,
            'sentiment_score': analysis_result.get('sentiment_score', 0)
        })
        
        logger.info(f"Message processed: User {username}, Risk Score: {risk_score}")
        
        return jsonify({
            'success': True,
            'message_id': chat_message.id,
            'risk_score': risk_score
        })
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Get chat messages with filtering options"""
    try:
        # Get query parameters
        channel = request.args.get('channel')
        limit = int(request.args.get('limit', 50))
        risk_threshold = float(request.args.get('risk_threshold', 0))
        
        # Build query
        query = ChatMessage.query
        
        if channel:
            query = query.filter(ChatMessage.channel == channel)
        
        if risk_threshold > 0:
            query = query.filter(ChatMessage.risk_score >= risk_threshold)
        
        # Get messages
        messages = query.order_by(ChatMessage.timestamp.desc()).limit(limit).all()
        
        # Format response
        result = []
        for msg in messages:
            result.append({
                'id': msg.id,
                'user_id': msg.user_id,
                'username': msg.username,
                'message': msg.message,
                'channel': msg.channel,
                'timestamp': msg.timestamp.isoformat(),
                'sentiment_score': msg.sentiment_score,
                'toxicity_score': msg.toxicity_score,
                'risk_score': msg.risk_score,
                'keywords_detected': json.loads(msg.keywords_detected or '[]')
            })
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error fetching messages: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get system alerts"""
    try:
        limit = int(request.args.get('limit', 20))
        status = request.args.get('status')
        
        query = Alert.query
        
        if status:
            query = query.filter(Alert.status == status)
        
        alerts = query.order_by(Alert.created_at.desc()).limit(limit).all()
        
        result = []
        for alert in alerts:
            result.append({
                'id': alert.id,
                'type': alert.alert_type,
                'severity': alert.severity,
                'message': alert.message,
                'user_id': alert.user_id,
                'username': alert.username,
                'status': alert.status,
                'created_at': alert.created_at.isoformat(),
                'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None
            })
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/alerts/<int:alert_id>/resolve', methods=['POST'])
def resolve_alert(alert_id):
    """Resolve an alert"""
    try:
        alert = Alert.query.get_or_404(alert_id)
        alert.status = 'resolved'
        alert.resolved_at = datetime.utcnow()
        
        db.session.commit()
        
        logger.info(f"Alert {alert_id} resolved")
        
        return jsonify({'success': True})
        
    except Exception as e:
        logger.error(f"Error resolving alert: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        # Get time range
        hours = int(request.args.get('hours', 24))
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Calculate stats
        total_messages = ChatMessage.query.filter(ChatMessage.timestamp >= since).count()
        high_risk_messages = ChatMessage.query.filter(
            ChatMessage.timestamp >= since,
            ChatMessage.risk_score >= 0.7
        ).count()
        
        active_alerts = Alert.query.filter(Alert.status == 'active').count()
        
        # Average sentiment
        avg_sentiment = db.session.query(db.func.avg(ChatMessage.sentiment_score)).filter(
            ChatMessage.timestamp >= since
        ).scalar() or 0
        
        return jsonify({
            'total_messages': total_messages,
            'high_risk_messages': high_risk_messages,
            'active_alerts': active_alerts,
            'average_sentiment': round(float(avg_sentiment), 3),
            'risk_percentage': round((high_risk_messages / max(total_messages, 1)) * 100, 2)
        })
        
    except Exception as e:
        logger.error(f"Error fetching stats: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def calculate_risk_score(analysis_result, keyword_matches):
    """Calculate overall risk score for a message"""
    base_score = 0
    
    # Sentiment analysis contribution
    sentiment_score = analysis_result.get('sentiment_score', 0)
    if sentiment_score < -0.5:  # Very negative
        base_score += 0.3
    elif sentiment_score < -0.2:  # Negative
        base_score += 0.1
    
    # Toxicity contribution
    toxicity_score = analysis_result.get('toxicity_score', 0)
    base_score += toxicity_score * 0.4
    
    # Keyword matches contribution
    if keyword_matches:
        high_risk_keywords = [kw for kw in keyword_matches if kw.get('severity') == 'high']
        medium_risk_keywords = [kw for kw in keyword_matches if kw.get('severity') == 'medium']
        
        base_score += len(high_risk_keywords) * 0.3
        base_score += len(medium_risk_keywords) * 0.15
    
    return min(base_score, 1.0)  # Cap at 1.0

def handle_suspicious_activity(message, analysis_result, keyword_matches):
    """Handle suspicious activity detection"""
    try:
        # Create suspicious activity record
        suspicious_activity = SuspiciousActivity(
            message_id=message.id,
            user_id=message.user_id,
            username=message.username,
            activity_type='high_risk_message',
            description=f"High risk message detected (score: {message.risk_score})",
            severity='high' if message.risk_score > 0.8 else 'medium',
            timestamp=datetime.utcnow()
        )
        
        db.session.add(suspicious_activity)
        
        # Create alert
        alert = Alert(
            alert_type='suspicious_message',
            severity='high' if message.risk_score > 0.8 else 'medium',
            message=f"Suspicious message from {message.username}: {message.message[:100]}...",
            user_id=message.user_id,
            username=message.username,
            status='active',
            created_at=datetime.utcnow()
        )
        
        db.session.add(alert)
        db.session.commit()
        
        # Send real-time alert to admins
        socketio.emit('new_alert', {
            'id': alert.id,
            'type': alert.alert_type,
            'severity': alert.severity,
            'message': alert.message,
            'username': alert.username,
            'created_at': alert.created_at.isoformat()
        }, room='admins')
        
        logger.warning(f"Suspicious activity detected: User {message.username}, Score: {message.risk_score}")
        
    except Exception as e:
        logger.error(f"Error handling suspicious activity: {str(e)}")

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'status': 'Connected to chat monitor'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('join_admin')
def handle_join_admin():
    """Handle admin joining admin room"""
    # In a real app, you'd verify admin credentials here
    socketio.server.enter_room(request.sid, 'admins')
    logger.info(f"Admin joined: {request.sid}")

if __name__ == '__main__':
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Create database tables
    create_tables()
    
    # Run the application
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)