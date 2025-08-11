#!/usr/bin/env python3
"""
Database initialization script for Chat Monitoring System
"""

import os
import sys
from datetime import datetime
from flask import Flask
from models.database import db, User, KeywordRule, ChatMessage, Alert
from config import Config

def create_app():
    """Create Flask application for database initialization"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize database
    db.init_app(app)
    
    return app

def init_database():
    """Initialize database with tables and sample data"""
    app = create_app()
    
    with app.app_context():
        try:
            # Create all tables
            print("Creating database tables...")
            db.create_all()
            print("✓ Database tables created successfully")
            
            # Create admin user
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin_user = User(
                    username='admin',
                    email='admin@chatmonitor.com',
                    is_admin=True,
                    is_active=True,
                    created_at=datetime.utcnow(),
                    last_seen=datetime.utcnow()
                )
                db.session.add(admin_user)
                print("✓ Admin user created")
            
            # Create sample users
            sample_users = [
                {'username': 'john_doe', 'email': 'john@example.com'},
                {'username': 'jane_smith', 'email': 'jane@example.com'},
                {'username': 'bob_wilson', 'email': 'bob@example.com'},
                {'username': 'alice_brown', 'email': 'alice@example.com'},
                {'username': 'charlie_davis', 'email': 'charlie@example.com'}
            ]
            
            for user_data in sample_users:
                existing_user = User.query.filter_by(username=user_data['username']).first()
                if not existing_user:
                    user = User(
                        username=user_data['username'],
                        email=user_data['email'],
                        is_admin=False,
                        is_active=True,
                        created_at=datetime.utcnow(),
                        last_seen=datetime.utcnow()
                    )
                    db.session.add(user)
            
            print("✓ Sample users created")
            
            # Load default keyword rules
            load_default_keyword_rules()
            
            # Create sample messages for testing
            create_sample_messages()
            
            # Commit all changes
            db.session.commit()
            print("✓ Database initialization completed successfully")
            
        except Exception as e:
            print(f"✗ Error initializing database: {str(e)}")
            db.session.rollback()
            sys.exit(1)

def load_default_keyword_rules():
    """Load default keyword rules into database"""
    try:
        # High-risk keywords
        high_risk_rules = [
            ('kill', 'violence', 'high'),
            ('murder', 'violence', 'high'),
            ('hate', 'harassment', 'high'),
            ('stupid', 'harassment', 'high'),
            ('threat', 'threats', 'high'),
            ('bomb', 'violence', 'high'),
            ('gun', 'violence', 'high'),
            ('die', 'violence', 'high'),
            ('hurt', 'violence', 'high'),
            ('destroy', 'violence', 'high')
        ]
        
        # Medium-risk keywords
        medium_risk_rules = [
            ('damn', 'profanity', 'medium'),
            ('hell', 'profanity', 'medium'),
            ('crap', 'profanity', 'medium'),
            ('click here', 'spam', 'medium'),
            ('buy now', 'spam', 'medium'),
            ('free money', 'spam', 'medium'),
            ('password', 'personal_info', 'medium'),
            ('phone number', 'personal_info', 'medium')
        ]
        
        # Low-risk keywords
        low_risk_rules = [
            ('annoying', 'mild_negative', 'low'),
            ('boring', 'mild_negative', 'low'),
            ('weird', 'mild_negative', 'low'),
            ('sad', 'attention_seeking', 'low'),
            ('lonely', 'attention_seeking', 'low')
        ]
        
        all_rules = high_risk_rules + medium_risk_rules + low_risk_rules
        
        for keyword, category, severity in all_rules:
            existing_rule = KeywordRule.query.filter_by(keyword=keyword).first()
            if not existing_rule:
                rule = KeywordRule(
                    keyword=keyword,
                    category=category,
                    severity=severity,
                    is_regex=False,
                    is_active=True,
                    created_at=datetime.utcnow(),
                    created_by=1  # Admin user
                )
                db.session.add(rule)
        
        # Add regex patterns
        regex_patterns = [
            (r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', 'personal_info', 'medium', 'Phone number pattern'),
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 'personal_info', 'medium', 'Email pattern'),
            (r'\b(?:http|https)://[^\s]+\b', 'links', 'low', 'URL pattern'),
            (r'\b(?:kill|murder)\s+(?:yourself|urself)\b', 'violence', 'high', 'Self-harm encouragement')
        ]
        
        for pattern, category, severity, description in regex_patterns:
            existing_rule = KeywordRule.query.filter_by(keyword=pattern).first()
            if not existing_rule:
                rule = KeywordRule(
                    keyword=pattern,
                    category=category,
                    severity=severity,
                    is_regex=True,
                    is_active=True,
                    created_at=datetime.utcnow(),
                    created_by=1  # Admin user
                )
                db.session.add(rule)
        
        print("✓ Default keyword rules loaded")
        
    except Exception as e:
        print(f"✗ Error loading keyword rules: {str(e)}")
        raise

def create_sample_messages():
    """Create sample messages for testing"""
    try:
        sample_messages = [
            {
                'user_id': 2,
                'username': 'john_doe',
                'message': 'Hello everyone! How is everyone doing today?',
                'channel': 'general',
                'sentiment_score': 0.5,
                'toxicity_score': 0.0,
                'risk_score': 0.1
            },
            {
                'user_id': 3,
                'username': 'jane_smith',
                'message': 'Thanks for the help with the project!',
                'channel': 'general',
                'sentiment_score': 0.7,
                'toxicity_score': 0.0,
                'risk_score': 0.0
            },
            {
                'user_id': 4,
                'username': 'bob_wilson',
                'message': 'This is really annoying and stupid',
                'channel': 'general',
                'sentiment_score': -0.6,
                'toxicity_score': 0.4,
                'risk_score': 0.5,
                'keywords_detected': '[{"keyword": "annoying", "category": "mild_negative", "severity": "low"}, {"keyword": "stupid", "category": "harassment", "severity": "high"}]'
            },
            {
                'user_id': 5,
                'username': 'alice_brown',
                'message': 'Can someone help me with this issue?',
                'channel': 'support',
                'sentiment_score': 0.1,
                'toxicity_score': 0.0,
                'risk_score': 0.0
            },
            {
                'user_id': 6,
                'username': 'charlie_davis',
                'message': 'I hate this system and want to destroy everything!',
                'channel': 'general',
                'sentiment_score': -0.8,
                'toxicity_score': 0.9,
                'risk_score': 0.85,
                'keywords_detected': '[{"keyword": "hate", "category": "harassment", "severity": "high"}, {"keyword": "destroy", "category": "violence", "severity": "high"}]',
                'is_flagged': True
            }
        ]
        
        for msg_data in sample_messages:
            message = ChatMessage(
                user_id=msg_data['user_id'],
                username=msg_data['username'],
                message=msg_data['message'],
                channel=msg_data['channel'],
                timestamp=datetime.utcnow(),
                sentiment_score=msg_data['sentiment_score'],
                toxicity_score=msg_data['toxicity_score'],
                risk_score=msg_data['risk_score'],
                keywords_detected=msg_data.get('keywords_detected'),
                message_length=len(msg_data['message']),
                contains_urls=False,
                contains_mentions=False,
                language_detected='en',
                is_flagged=msg_data.get('is_flagged', False)
            )
            db.session.add(message)
        
        # Create sample alert for high-risk message
        alert = Alert(
            alert_type='suspicious_message',
            severity='high',
            message='High-risk message detected from charlie_davis: "I hate this system and want to destroy everything!"',
            user_id=6,
            username='charlie_davis',
            message_id=5,  # Assuming this will be the 5th message
            status='active',
            created_at=datetime.utcnow()
        )
        db.session.add(alert)
        
        print("✓ Sample messages and alerts created")
        
    except Exception as e:
        print(f"✗ Error creating sample messages: {str(e)}")
        raise

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'models/trained_models',
        'static/css',
        'static/js',
        'static/images'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def main():
    """Main initialization function"""
    print("=" * 50)
    print("Chat Monitoring System - Database Initialization")
    print("=" * 50)
    
    try:
        # Create necessary directories
        create_directories()
        
        # Initialize database
        init_database()
        
        print("\n" + "=" * 50)
        print("✓ Initialization completed successfully!")
        print("=" * 50)
        print("\nNext steps:")
        print("1. Run 'python app.py' to start the application")
        print("2. Open http://localhost:5000 in your browser")
        print("3. Use the chat simulator to test the system")
        print("\nDefault admin credentials:")
        print("Username: admin")
        print("Email: admin@chatmonitor.com")
        
    except Exception as e:
        print(f"\n✗ Initialization failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()