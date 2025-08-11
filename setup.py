#!/usr/bin/env python3
"""
Chat Monitoring System - Complete Setup Script
"""

import os
import sys
import subprocess
import time

def print_header():
    """Print setup header"""
    print("🛡️" * 25)
    print("  CHAT MONITORING SYSTEM SETUP")
    print("🛡️" * 25)
    print()
    print("This script will set up the complete Chat Monitoring System")
    print("with AI/ML analysis, keyword detection, and real-time alerts.")
    print()

def print_step(step_num, total_steps, description):
    """Print current step"""
    print(f"📋 Step {step_num}/{total_steps}: {description}")
    print("-" * 50)

def run_command(command, description):
    """Run a command and handle errors"""
    try:
        print(f"Running: {description}")
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✅ Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print_header()
    
    total_steps = 6
    
    # Step 1: Install dependencies
    print_step(1, total_steps, "Installing Python dependencies")
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing packages"):
        print("❌ Failed to install dependencies. Please check your internet connection.")
        sys.exit(1)
    print()
    
    # Step 2: Setup NLTK data
    print_step(2, total_steps, "Setting up NLTK data")
    nltk_setup = """
import nltk
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('vader_lexicon', quiet=True)
print('NLTK data downloaded successfully')
"""
    
    if not run_command(f"{sys.executable} -c \"{nltk_setup}\"", "Downloading NLTK data"):
        print("⚠️ NLTK data download failed, but continuing...")
    print()
    
    # Step 3: Initialize database
    print_step(3, total_steps, "Initializing database")
    if not run_command(f"{sys.executable} init_db.py", "Creating database and tables"):
        print("❌ Database initialization failed")
        sys.exit(1)
    print()
    
    # Step 4: Test system components
    print_step(4, total_steps, "Testing system components")
    test_code = """
try:
    from services.ml_analyzer import MLAnalyzer
    from services.keyword_detector import KeywordDetector
    from services.alert_manager import AlertManager
    
    # Test ML analyzer
    analyzer = MLAnalyzer()
    result = analyzer.analyze_message('This is a test message')
    
    # Test keyword detector
    detector = KeywordDetector()
    matches = detector.detect_keywords('This is a test message')
    
    print('All components loaded successfully')
except Exception as e:
    print(f'Component test failed: {e}')
    exit(1)
"""
    
    if not run_command(f"{sys.executable} -c \"{test_code}\"", "Testing components"):
        print("❌ Component testing failed")
        sys.exit(1)
    print()
    
    # Step 5: Create startup scripts
    print_step(5, total_steps, "Creating startup scripts")
    
    # Create Windows batch file
    batch_content = """@echo off
echo Starting Chat Monitoring System...
python app.py
pause
"""
    
    with open('start_windows.bat', 'w') as f:
        f.write(batch_content)
    
    # Create Unix shell script
    shell_content = """#!/bin/bash
echo "Starting Chat Monitoring System..."
python3 app.py
"""
    
    with open('start_unix.sh', 'w') as f:
        f.write(shell_content)
    
    # Make shell script executable on Unix systems
    if os.name != 'nt':
        os.chmod('start_unix.sh', 0o755)
    
    print("✅ Startup scripts created")
    print()
    
    # Step 6: Final verification
    print_step(6, total_steps, "Final verification")
    
    # Check if all required files exist
    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        '.env',
        'models/database.py',
        'services/ml_analyzer.py',
        'services/keyword_detector.py',
        'services/alert_manager.py',
        'templates/index.html',
        'static/js/app.js',
        'config/keywords.json'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing required files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        sys.exit(1)
    
    print("✅ All required files present")
    print()
    
    # Success message
    print("🎉" * 25)
    print("  SETUP COMPLETED SUCCESSFULLY!")
    print("🎉" * 25)
    print()
    print("📋 NEXT STEPS:")
    print("1. Start the application:")
    if os.name == 'nt':
        print("   • Double-click 'start_windows.bat'")
        print("   • Or run: python app.py")
    else:
        print("   • Run: ./start_unix.sh")
        print("   • Or run: python3 app.py")
    
    print()
    print("2. Open your web browser and go to:")
    print("   🌐 http://localhost:5000")
    print()
    print("3. Test the system:")
    print("   📊 Use the dashboard to monitor activity")
    print("   🎮 Try the chat simulator with preset messages")
    print("   🧪 Run: python test_system.py")
    print("   🎭 Run: python demo.py")
    print()
    print("4. Optional configuration:")
    print("   📧 Edit .env file to configure email alerts")
    print("   🔧 Modify config/keywords.json to customize keywords")
    print()
    print("📚 FEATURES:")
    print("   • Real-time chat monitoring")
    print("   • AI/ML sentiment and toxicity analysis")
    print("   • Keyword and pattern detection")
    print("   • Risk scoring and alerting")
    print("   • Interactive dashboard")
    print("   • WebSocket real-time updates")
    print()
    print("🆘 SUPPORT:")
    print("   • Check README.md for detailed documentation")
    print("   • Review logs in the 'logs' directory")
    print("   • Test individual components with test scripts")
    print()
    
    # Ask if user wants to start the application now
    try:
        choice = input("Would you like to start the application now? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            print("\n🚀 Starting Chat Monitoring System...")
            print("Press Ctrl+C to stop the server")
            print("Dashboard will be available at: http://localhost:5000")
            print("-" * 60)
            
            # Import and run the application
            try:
                from app import app, socketio
                socketio.run(app, debug=True, host='0.0.0.0', port=5000)
            except KeyboardInterrupt:
                print("\n\n👋 Chat Monitoring System stopped")
            except Exception as e:
                print(f"\n❌ Error starting application: {e}")
        else:
            print("\n👍 Setup complete! Run 'python app.py' when ready to start.")
            
    except KeyboardInterrupt:
        print("\n\n👋 Setup completed. Run 'python app.py' to start the application.")

if __name__ == '__main__':
    main()