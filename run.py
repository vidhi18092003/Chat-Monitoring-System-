#!/usr/bin/env python3
"""
Chat Monitoring System - Application Runner
"""

import os
import sys
import subprocess
import time

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    
    try:
        import flask
        import flask_sqlalchemy
        import flask_socketio
        import sklearn
        import nltk
        import textblob
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def setup_nltk_data():
    """Download required NLTK data"""
    print("Setting up NLTK data...")
    
    try:
        import nltk
        
        # Download required NLTK data
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        nltk.download('vader_lexicon', quiet=True)
        
        print("✓ NLTK data setup complete")
        return True
    except Exception as e:
        print(f"✗ Error setting up NLTK data: {e}")
        return False

def initialize_database():
    """Initialize database if needed"""
    print("Checking database...")
    
    if not os.path.exists('chat_monitor.db'):
        print("Database not found. Initializing...")
        try:
            subprocess.run([sys.executable, 'init_db.py'], check=True)
            print("✓ Database initialized successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error initializing database: {e}")
            return False
    else:
        print("✓ Database found")
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'models/trained_models',
        'static/css',
        'static/js',
        'config'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def main():
    """Main runner function"""
    print("=" * 60)
    print("🛡️  Chat Monitoring System")
    print("=" * 60)
    
    # Create necessary directories
    create_directories()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Setup NLTK data
    if not setup_nltk_data():
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 Starting Chat Monitoring System...")
    print("=" * 60)
    print("📊 Dashboard: http://localhost:5000")
    print("🔧 API Docs: http://localhost:5000/api")
    print("⚡ WebSocket: ws://localhost:5000")
    print("=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        # Start the Flask application
        from app import app, socketio
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\n👋 Chat Monitoring System stopped")
    except Exception as e:
        print(f"\n✗ Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()