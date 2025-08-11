from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    """User model for chat participants"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Risk profile
    risk_score = db.Column(db.Float, default=0.0)
    warning_count = db.Column(db.Integer, default=0)
    is_flagged = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_seen': self.last_seen.isoformat(),
            'risk_score': self.risk_score,
            'warning_count': self.warning_count,
            'is_flagged': self.is_flagged
        }

class ChatMessage(db.Model):
    """Chat message model with ML analysis results"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    username = db.Column(db.String(80), nullable=False)
    message = db.Column(db.Text, nullable=False)
    channel = db.Column(db.String(50), default='general')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # ML Analysis results
    sentiment_score = db.Column(db.Float, default=0.0)  # -1 to 1
    toxicity_score = db.Column(db.Float, default=0.0)   # 0 to 1
    risk_score = db.Column(db.Float, default=0.0, index=True)      # 0 to 1
    keywords_detected = db.Column(db.Text)  # JSON string
    
    # Message metadata
    message_length = db.Column(db.Integer)
    contains_urls = db.Column(db.Boolean, default=False)
    contains_mentions = db.Column(db.Boolean, default=False)
    language_detected = db.Column(db.String(10))
    
    # Moderation
    is_flagged = db.Column(db.Boolean, default=False)
    is_deleted = db.Column(db.Boolean, default=False)
    moderated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    moderated_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<ChatMessage {self.id} by {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'message': self.message,
            'channel': self.channel,
            'timestamp': self.timestamp.isoformat(),
            'sentiment_score': self.sentiment_score,
            'toxicity_score': self.toxicity_score,
            'risk_score': self.risk_score,
            'keywords_detected': json.loads(self.keywords_detected or '[]'),
            'message_length': self.message_length,
            'contains_urls': self.contains_urls,
            'contains_mentions': self.contains_mentions,
            'language_detected': self.language_detected,
            'is_flagged': self.is_flagged,
            'is_deleted': self.is_deleted
        }

class Alert(db.Model):
    """Alert model for suspicious activities"""
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(50), nullable=False, index=True)
    severity = db.Column(db.String(20), nullable=False, index=True)  # low, medium, high, critical
    message = db.Column(db.Text, nullable=False)
    
    # Related entities
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    username = db.Column(db.String(80), nullable=True)
    message_id = db.Column(db.Integer, db.ForeignKey('chat_messages.id'), nullable=True)
    
    # Alert lifecycle
    status = db.Column(db.String(20), default='active', index=True)  # active, resolved, dismissed
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    resolved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Additional data
    alert_metadata = db.Column(db.Text)  # JSON string for additional alert data
    
    def __repr__(self):
        return f'<Alert {self.id}: {self.alert_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'message': self.message,
            'user_id': self.user_id,
            'username': self.username,
            'message_id': self.message_id,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolved_by': self.resolved_by,
            'metadata': json.loads(self.alert_metadata or '{}')
        }

class SuspiciousActivity(db.Model):
    """Model for tracking suspicious user activities"""
    __tablename__ = 'suspicious_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    username = db.Column(db.String(80), nullable=False)
    message_id = db.Column(db.Integer, db.ForeignKey('chat_messages.id'), nullable=True)
    
    activity_type = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Analysis data
    risk_factors = db.Column(db.Text)  # JSON string
    confidence_score = db.Column(db.Float, default=0.0)
    
    # Investigation
    investigated = db.Column(db.Boolean, default=False)
    investigated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    investigated_at = db.Column(db.DateTime, nullable=True)
    investigation_notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<SuspiciousActivity {self.id}: {self.activity_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'message_id': self.message_id,
            'activity_type': self.activity_type,
            'description': self.description,
            'severity': self.severity,
            'timestamp': self.timestamp.isoformat(),
            'risk_factors': json.loads(self.risk_factors or '{}'),
            'confidence_score': self.confidence_score,
            'investigated': self.investigated,
            'investigated_by': self.investigated_by,
            'investigated_at': self.investigated_at.isoformat() if self.investigated_at else None,
            'investigation_notes': self.investigation_notes
        }

class KeywordRule(db.Model):
    """Model for keyword detection rules"""
    __tablename__ = 'keyword_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    keyword = db.Column(db.String(100), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False)
    severity = db.Column(db.String(20), nullable=False)  # low, medium, high
    is_regex = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Usage statistics
    match_count = db.Column(db.Integer, default=0)
    last_matched = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<KeywordRule {self.keyword}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'keyword': self.keyword,
            'category': self.category,
            'severity': self.severity,
            'is_regex': self.is_regex,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
            'match_count': self.match_count,
            'last_matched': self.last_matched.isoformat() if self.last_matched else None
        }

class SystemLog(db.Model):
    """Model for system logs and audit trail"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(20), nullable=False, index=True)  # INFO, WARNING, ERROR, CRITICAL
    message = db.Column(db.Text, nullable=False)
    module = db.Column(db.String(50), nullable=False)
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    username = db.Column(db.String(80), nullable=True)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Additional context
    request_id = db.Column(db.String(50), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(200), nullable=True)
    
    def __repr__(self):
        return f'<SystemLog {self.id}: {self.level}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'level': self.level,
            'message': self.message,
            'module': self.module,
            'user_id': self.user_id,
            'username': self.username,
            'timestamp': self.timestamp.isoformat(),
            'request_id': self.request_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent
        }