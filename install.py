#!/usr/bin/env python3
"""
Chat Monitoring System - Installation Script
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("Installing Python dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing dependencies: {e}")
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
        
        print("✓ NLTK data downloaded successfully")
        return True
    except Exception as e:
        print(f"✗ Error setting up NLTK data: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'models/trained_models',
        'static/css',
        'static/js',
        'static/images',
        'config'
    ]
    
    print("Creating directories...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created: {directory}")

def setup_environment():
    """Setup environment file"""
    env_file = '.env'
    
    if not os.path.exists(env_file):
        print("Creating environment configuration...")
        
        env_content = """# Flask Configuration
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# Database Configuration
DATABASE_URL=sqlite:///chat_monitor.db

# ML Model Configuration
ML_MODEL_PATH=models/trained_models

# Keyword Detection Configuration
KEYWORDS_CONFIG_PATH=config/keywords.json

# Alert Configuration
ALERT_EMAIL_ENABLED=False
ALERT_EMAIL_SMTP_SERVER=smtp.gmail.com
ALERT_EMAIL_PORT=587
ALERT_EMAIL_USERNAME=your-email@gmail.com
ALERT_EMAIL_PASSWORD=your-app-password
ALERT_EMAIL_FROM=your-email@gmail.com
ALERT_EMAIL_TO=admin@example.com

# Risk Scoring Thresholds
HIGH_RISK_THRESHOLD=0.7
MEDIUM_RISK_THRESHOLD=0.4

# Rate Limiting
RATE_LIMIT_ENABLED=True
RATE_LIMIT_MESSAGES_PER_MINUTE=30

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/chat_monitor.log
"""
        
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        print("✓ Environment file created")
    else:
        print("✓ Environment file already exists")

def initialize_database():
    """Initialize the database"""
    print("Initializing database...")
    
    try:
        subprocess.check_call([sys.executable, 'init_db.py'])
        print("✓ Database initialized successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error initializing database: {e}")
        return False

def run_tests():
    """Run basic system tests"""
    print("Running system tests...")
    
    try:
        # Test imports
        from services.ml_analyzer import MLAnalyzer
        from services.keyword_detector import KeywordDetector
        from services.alert_manager import AlertManager
        
        # Test ML analyzer
        analyzer = MLAnalyzer()
        result = analyzer.analyze_message("This is a test message")
        
        # Test keyword detector
        detector = KeywordDetector()
        matches = detector.detect_keywords("This is a test message")
        
        print("✓ All components loaded successfully")
        return True
        
    except Exception as e:
        print(f"✗ Component test failed: {e}")
        return False

def main():
    """Main installation function"""
    print("=" * 60)
    print("🛡️  Chat Monitoring System - Installation")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Setup environment
    setup_environment()
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Setup NLTK data
    if not setup_nltk_data():
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        sys.exit(1)
    
    # Run tests
    if not run_tests():
        print("⚠ Some tests failed, but installation may still work")
    
    print("\n" + "=" * 60)
    print("🎉 Installation completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run the application:")
    print("   python app.py")
    print("   or")
    print("   python run.py")
    print("\n2. Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n3. Test the system:")
    print("   python test_system.py")
    print("\n4. Configure email alerts (optional):")
    print("   Edit the .env file with your email settings")
    print("=" * 60)

if __name__ == '__main__':
    main()