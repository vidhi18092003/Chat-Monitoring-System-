# Chat Monitoring System

A comprehensive real-time chat monitoring system with AI/ML-powered content analysis, keyword detection, and automated alerting capabilities.

## Features

### 🤖 AI/ML Analysis
- **Sentiment Analysis**: Real-time sentiment scoring using TextBlob
- **Toxicity Detection**: Custom-trained ML model for toxic content detection
- **Spam Detection**: Pattern-based spam and promotional content identification
- **Language Detection**: Automatic language identification

### 🔍 Keyword Spotting
- **Multi-level Risk Categories**: High, medium, and low-risk keyword classification
- **Regex Pattern Matching**: Advanced pattern detection for complex threats
- **Customizable Rules**: Easy-to-configure keyword rules and categories
- **Context Analysis**: Keyword detection with surrounding context

### 📊 Real-time Monitoring
- **Live Dashboard**: Real-time statistics and monitoring interface
- **WebSocket Integration**: Instant updates for new messages and alerts
- **Risk Scoring**: Comprehensive risk assessment for each message
- **Visual Analytics**: Charts and graphs for trend analysis

### 🚨 Alert System
- **Multi-channel Alerts**: Email, WebSocket, and desktop notifications
- **Severity Levels**: Configurable alert thresholds and escalation
- **Alert Management**: Track, resolve, and manage security alerts
- **Automated Response**: Configurable automated actions for high-risk content

### 📱 Modern Frontend
- **Responsive Design**: Bootstrap-based responsive interface
- **Real-time Updates**: Live data updates without page refresh
- **Interactive Charts**: Chart.js integration for data visualization
- **Tabbed Interface**: Organized dashboard, messages, alerts, and settings

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (React/JS)    │◄──►│   (Flask)       │◄──►│   (SQLite)      │
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • API Routes    │    │ • Messages      │
│ • Real-time UI  │    │ • WebSocket     │    │ • Alerts        │
│ • Charts        │    │ • ML Analysis   │    │ • Users         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                    ┌─────────────────┐
                    │   ML Services   │
                    │                 │
                    │ • Sentiment     │
                    │ • Toxicity      │
                    │ • Keywords      │
                    │ • Risk Scoring  │
                    └─────────────────┘
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for cloning)

### Quick Setup

1. **Clone or Download the Project**
   ```bash
   git clone <repository-url>
   cd chat-monitoring-system
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize the Database**
   ```bash
   python init_db.py
   ```

4. **Run the Application**
   ```bash
   python app.py
   ```

5. **Access the Dashboard**
   Open your browser and navigate to: `http://localhost:5000`

### Detailed Setup

#### 1. Environment Configuration
Copy the `.env.example` file to `.env` and configure your settings:

```bash
cp .env.example .env
```

Edit the `.env` file with your specific configuration:
- Database URL
- Email settings (for alerts)
- Risk thresholds
- API keys (if using external services)

#### 2. Database Setup
The system uses SQLite by default for development. For production, configure PostgreSQL:

```python
# In config.py, update the production database URL
SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/chat_monitor'
```

#### 3. ML Model Training
The system includes pre-trained models, but you can retrain with your own data:

```python
from services.ml_analyzer import MLAnalyzer

analyzer = MLAnalyzer()
training_data = [
    {'text': 'You are stupid', 'label': 1},
    {'text': 'Have a great day', 'label': 0},
    # Add more training data...
]
result = analyzer.retrain_toxicity_model(training_data)
```

## Usage

### Dashboard Overview
The main dashboard provides:
- **Real-time Statistics**: Message counts, risk levels, active alerts
- **Trend Charts**: Risk score trends and alert distribution
- **Recent Activity**: Latest high-risk messages and alerts

### Message Monitoring
- **Live Feed**: Real-time message stream with risk analysis
- **Filtering**: Filter by channel, risk level, and time period
- **Detailed Analysis**: View sentiment, toxicity, and keyword matches

### Alert Management
- **Active Alerts**: View and manage current security alerts
- **Alert History**: Track resolved alerts and response times
- **Notification Settings**: Configure email, sound, and desktop alerts

### Chat Simulator
Test the monitoring system with:
- **Preset Messages**: Pre-configured test messages with known risk levels
- **Custom Messages**: Send your own test messages
- **Real-time Analysis**: See immediate analysis results

## Configuration

### Risk Thresholds
Adjust risk scoring thresholds in the settings or `.env` file:
- `HIGH_RISK_THRESHOLD=0.7` (70% and above)
- `MEDIUM_RISK_THRESHOLD=0.4` (40% and above)

### Keyword Rules
Customize keyword detection in `config/keywords.json`:

```json
{
  "high_risk": {
    "violence": ["kill", "murder", "harm"],
    "threats": ["threat", "revenge", "payback"]
  },
  "medium_risk": {
    "profanity": ["damn", "hell", "crap"],
    "spam": ["click here", "buy now", "free money"]
  }
}
```

### Email Alerts
Configure email notifications in `.env`:
```
ALERT_EMAIL_ENABLED=True
ALERT_EMAIL_SMTP_SERVER=smtp.gmail.com
ALERT_EMAIL_PORT=587
ALERT_EMAIL_USERNAME=your-email@gmail.com
ALERT_EMAIL_PASSWORD=your-app-password
```

## API Documentation

### Send Message
```http
POST /api/chat/send
Content-Type: application/json

{
  "user_id": 123,
  "username": "john_doe",
  "message": "Hello everyone!",
  "channel": "general"
}
```

### Get Messages
```http
GET /api/messages?channel=general&risk_threshold=0.5&limit=50
```

### Get Alerts
```http
GET /api/alerts?status=active&limit=20
```

### Get Statistics
```http
GET /api/stats?hours=24
```

## WebSocket Events

### Client to Server
- `join_admin`: Join admin room for alerts
- `connect`: Initial connection

### Server to Client
- `new_message`: New chat message received
- `new_alert`: New security alert generated
- `connected`: Connection confirmation

## Development

### Project Structure
```
chat-monitoring-system/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── models/
│   ├── __init__.py
│   └── database.py       # Database models
├── services/
│   ├── __init__.py
│   ├── ml_analyzer.py    # ML analysis service
│   ├── keyword_detector.py # Keyword detection
│   └── alert_manager.py  # Alert management
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   └── js/
│       └── app.js        # Frontend JavaScript
├── config/
│   └── keywords.json     # Keyword configuration
└── logs/                 # Application logs
```

### Adding New Features

#### Custom ML Models
1. Create a new analyzer in `services/`
2. Integrate with the main `MLAnalyzer` class
3. Update the risk scoring algorithm

#### New Alert Channels
1. Add channel handler in `AlertManager`
2. Update configuration options
3. Add UI controls in settings

#### Additional Filters
1. Update database models if needed
2. Add API endpoints in `app.py`
3. Update frontend filtering options

## Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   export FLASK_ENV=production
   export DATABASE_URL=postgresql://user:pass@localhost/chatmonitor
   ```

2. **Database Migration**
   ```bash
   python -c "from app import db; db.create_all()"
   ```

3. **Web Server (Gunicorn)**
   ```bash
   pip install gunicorn
   gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app
   ```

4. **Reverse Proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       location /socket.io/ {
           proxy_pass http://127.0.0.1:5000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "--worker-class", "eventlet", "-w", "1", "--bind", "0.0.0.0:5000", "app:app"]
```

## Security Considerations

- **Data Privacy**: Ensure compliance with data protection regulations
- **Access Control**: Implement proper authentication and authorization
- **Rate Limiting**: Configure appropriate rate limits for API endpoints
- **Input Validation**: Validate and sanitize all user inputs
- **Secure Communication**: Use HTTPS in production
- **Database Security**: Use strong passwords and encrypted connections

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check database URL in `.env`
   - Ensure database server is running
   - Verify credentials and permissions

2. **ML Model Loading Error**
   - Check if model files exist in `models/trained_models/`
   - Verify NLTK data is downloaded
   - Check file permissions

3. **WebSocket Connection Issues**
   - Verify SocketIO version compatibility
   - Check firewall settings
   - Ensure proper CORS configuration

4. **Email Alerts Not Working**
   - Verify SMTP settings in `.env`
   - Check email credentials
   - Ensure "Less secure app access" is enabled (Gmail)

### Logging
Check application logs in the `logs/` directory:
- `chat_monitor.log`: Main application log
- Error details and stack traces
- Performance metrics and statistics

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting section

## Acknowledgments

- **TextBlob** for sentiment analysis
- **scikit-learn** for machine learning capabilities
- **Flask-SocketIO** for real-time communication
- **Bootstrap** for responsive UI design
- **Chart.js** for data visualization