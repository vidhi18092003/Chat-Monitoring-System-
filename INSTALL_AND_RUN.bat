@echo off
color 0A
echo.
echo ========================================
echo   CHAT MONITORING SYSTEM INSTALLER
echo ========================================
echo.

REM Check if Python is installed
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ PYTHON NOT FOUND
    echo.
    echo Python is required but not installed or not in PATH.
    echo.
    echo PLEASE FOLLOW THESE STEPS:
    echo 1. Go to: https://www.python.org/downloads/
    echo 2. Download Python 3.12.x
    echo 3. Run the installer
    echo 4. ⚠️  IMPORTANT: Check "Add Python to PATH"
    echo 5. Complete the installation
    echo 6. Restart your computer
    echo 7. Run this script again
    echo.
    echo Alternatively, install from Microsoft Store:
    echo 1. Open Microsoft Store
    echo 2. Search "Python 3.12"
    echo 3. Install Python 3.12
    echo.
    pause
    exit /b 1
)

echo ✅ Python found!
python --version

echo.
echo [2/6] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo.
echo [3/6] Installing required packages...
echo This may take a few minutes...
python -m pip install flask flask-sqlalchemy flask-socketio scikit-learn nltk textblob python-dotenv eventlet --quiet

if errorlevel 1 (
    echo ❌ Package installation failed
    echo Try running as Administrator or check your internet connection
    pause
    exit /b 1
)

echo ✅ Packages installed successfully!

echo.
echo [4/6] Setting up NLTK data...
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True); nltk.download('vader_lexicon', quiet=True); print('✅ NLTK data downloaded')"

echo.
echo [5/6] Initializing database...
python init_db.py

if errorlevel 1 (
    echo ❌ Database initialization failed
    pause
    exit /b 1
)

echo ✅ Database initialized successfully!

echo.
echo [6/6] Starting the Chat Monitoring System...
echo.
echo ========================================
echo   🚀 SYSTEM STARTING
echo ========================================
echo.
echo ✅ Setup completed successfully!
echo.
echo The dashboard will be available at:
echo 👉 http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.
echo Starting server now...
echo.

python app.py

echo.
echo Server stopped.
pause