# 🚀 Complete Setup Instructions for Chat Monitoring System

## ❗ Current Issue
You're getting a connection error because Python isn't installed or the server isn't running yet.

## 📋 Step-by-Step Solution

### Step 1: Install Python (Required)

#### Option A: Download from Python.org (Recommended)
1. **Go to**: https://www.python.org/downloads/
2. **Click**: "Download Python 3.12.x" (the big yellow button)
3. **Run the installer** when it downloads
4. **⚠️ CRITICAL**: Check the box "Add Python to PATH" at the bottom
5. **Click**: "Install Now"
6. **Wait** for installation to complete
7. **Restart** your computer

#### Option B: Microsoft Store (Alternative)
1. **Open**: Microsoft Store
2. **Search**: "Python 3.12"
3. **Install**: Python 3.12 from Microsoft Store
4. This automatically adds Python to PATH

### Step 2: Verify Python Installation
1. **Open**: Command Prompt (Win + R, type "cmd", Enter)
2. **Type**: `python --version`
3. **Should see**: `Python 3.12.x` or similar
4. **If not working**: Try `py --version`

### Step 3: Install Required Packages
Open Command Prompt and run these commands one by one:

```cmd
python -m pip install --upgrade pip
python -m pip install flask
python -m pip install flask-sqlalchemy
python -m pip install flask-socketio
python -m pip install scikit-learn
python -m pip install nltk
python -m pip install textblob
python -m pip install python-dotenv
python -m pip install eventlet
```

Or install all at once:
```cmd
python -m pip install flask flask-sqlalchemy flask-socketio scikit-learn nltk textblob python-dotenv eventlet
```

### Step 4: Navigate to Project Directory
```cmd
cd "C:\Users\vinay\Desktop\IS PROJECT"
```

### Step 5: Initialize the Database
```cmd
python init_db.py
```

### Step 6: Start the Server
```cmd
python app.py
```

You should see:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
```

### Step 7: Access the Dashboard
1. **Open your web browser**
2. **Go to**: http://localhost:5000
3. **You should see**: The Chat Monitoring Dashboard

## 🔧 Troubleshooting

### "python is not recognized"
- **Solution 1**: Restart your computer after installing Python
- **Solution 2**: Manually add Python to PATH:
  1. Search "Environment Variables" in Windows Start Menu
  2. Click "Edit the system environment variables"
  3. Click "Environment Variables"
  4. Under "System Variables", find "Path" and click "Edit"
  5. Click "New" and add: `C:\Users\vinay\AppData\Local\Programs\Python\Python312`
  6. Click "New" and add: `C:\Users\vinay\AppData\Local\Programs\Python\Python312\Scripts`
  7. Click "OK" on all windows
  8. Restart Command Prompt

### "Module not found" errors
```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### "Permission denied" errors
Run Command Prompt as Administrator:
1. Right-click Command Prompt
2. Select "Run as administrator"
3. Try the commands again

### Port 5000 already in use
```cmd
netstat -ano | findstr :5000
taskkill /PID [PID_NUMBER] /F
```

## 🎯 Quick Test After Setup

Once the server is running, test it:

1. **Open a new Command Prompt window**
2. **Navigate to project**: `cd "C:\Users\vinay\Desktop\IS PROJECT"`
3. **Run test**: `python test_system.py`
4. **Or run demo**: `python demo.py`

## 📱 What You Should See

### In Command Prompt:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
* Restarting with stat
* Debugger is active!
```

### In Browser (http://localhost:5000):
- Dashboard with statistics
- Real-time charts
- Message monitoring interface
- Chat simulator for testing

## 🆘 Still Having Issues?

### Check These Files Exist:
- `app.py` ✓
- `requirements.txt` ✓
- `init_db.py` ✓
- `models/database.py` ✓

### Try Alternative Python Commands:
- `py app.py` (instead of `python app.py`)
- `python3 app.py` (on some systems)

### Check Python Installation:
```cmd
where python
python -c "print('Python is working!')"
```

## 🎉 Success Indicators

You'll know it's working when:
1. ✅ Command shows "Running on http://127.0.0.1:5000"
2. ✅ Browser loads the dashboard at http://localhost:5000
3. ✅ You can send test messages in the Simulator tab
4. ✅ Real-time analysis appears in the Dashboard

## 📞 Next Steps After Success

1. **Test the system** with the Simulator tab
2. **Try different message types** (safe, medium risk, high risk)
3. **Watch real-time alerts** in the Alerts tab
4. **Explore the dashboard** features
5. **Run the demo**: `python demo.py`