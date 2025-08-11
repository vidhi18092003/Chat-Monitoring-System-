import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database settings
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///chat_monitor.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # ML Model settings
    ML_MODEL_PATH = os.environ.get('ML_MODEL_PATH') or 'models/trained_models'
    
    # Keyword detection settings
    KEYWORDS_CONFIG_PATH = os.environ.get('KEYWORDS_CONFIG_PATH') or 'config/keywords.json'
    
    # Alert settings
    ALERT_EMAIL_ENABLED = os.environ.get('ALERT_EMAIL_ENABLED', 'False').lower() == 'true'
    ALERT_EMAIL_SMTP_SERVER = os.environ.get('ALERT_EMAIL_SMTP_SERVER')
    ALERT_EMAIL_PORT = int(os.environ.get('ALERT_EMAIL_PORT', 587))
    ALERT_EMAIL_USERNAME = os.environ.get('ALERT_EMAIL_USERNAME')
    ALERT_EMAIL_PASSWORD = os.environ.get('ALERT_EMAIL_PASSWORD')
    ALERT_EMAIL_FROM = os.environ.get('ALERT_EMAIL_FROM')
    ALERT_EMAIL_TO = os.environ.get('ALERT_EMAIL_TO', '').split(',')
    
    # Risk scoring thresholds
    HIGH_RISK_THRESHOLD = float(os.environ.get('HIGH_RISK_THRESHOLD', 0.7))
    MEDIUM_RISK_THRESHOLD = float(os.environ.get('MEDIUM_RISK_THRESHOLD', 0.4))
    
    # Rate limiting
    RATE_LIMIT_ENABLED = os.environ.get('RATE_LIMIT_ENABLED', 'True').lower() == 'true'
    RATE_LIMIT_MESSAGES_PER_MINUTE = int(os.environ.get('RATE_LIMIT_MESSAGES_PER_MINUTE', 30))
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/chat_monitor.log')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///chat_monitor_dev.db'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://user:pass@localhost/chat_monitor'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}