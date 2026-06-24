# Quick Setup Guide - Contact Book Application

## For Windows Users

### Prerequisites Check
- [ ] Python 3.7+ installed (Check: `python --version`)
- [ ] MongoDB installed and running (Check: `mongod` command works)
- [ ] pip installed (usually comes with Python)

### Step-by-Step Setup

#### 1. Navigate to Project Folder
```powershell
cd C:\Users\YourUsername\OneDrive\Desktop\contactbk
```

#### 2. Create Virtual Environment
```powershell
python -m venv venv
```

#### 3. Activate Virtual Environment
```powershell
venv\Scripts\activate
```
You should see `(venv)` prefix in your terminal.

#### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

Expected output:
```
Successfully installed Flask-2.3.3 PyMongo-4.5.0 Werkzeug-2.3.7
```

#### 5. Start MongoDB (if not already running)
Open a new PowerShell/Command Prompt and run:
```powershell
mongod
```
You should see output like: `Waiting for connections on port 27017`

#### 6. Run Flask Application
In the first PowerShell (with venv activated), run:
```powershell
python app.py
```

Expected output:
```
✓ Connected to MongoDB successfully!
 * Running on http://127.0.0.1:5000
```

#### 7. Open in Browser
Navigate to: `http://127.0.0.1:5000`

### Verify Installation

#### Check Python Version
```powershell
python --version
```
Should be 3.7 or higher

#### Check MongoDB Connection
Open a new PowerShell and run:
```powershell
python -c "from pymongo import MongoClient; print(MongoClient('mongodb://localhost:27017/').server_info())"
```
Should show MongoDB server info without errors

#### Check Flask Installation
```powershell
python -c "import flask; print(flask.__version__)"
```
Should show Flask version

### Verify All Dependencies
```powershell
pip list
```
Should show:
- Flask
- PyMongo
- Werkzeug

### Common Windows Issues & Solutions

#### Issue: Python command not found
**Solution**: 
- Check if Python is in PATH
- Reinstall Python and select "Add Python to PATH"
- Use `python3` instead of `python`

#### Issue: MongoDB connection failed
**Solution**:
1. Install MongoDB Community Edition for Windows
2. MongoDB should be running as a service
3. Check if port 27017 is open
4. Run `mongod` in a separate terminal

#### Issue: Port 5000 already in use
**Solution**:
- Find process: `netstat -ano | findstr :5000`
- Kill process: `taskkill /PID <PID> /F`
- Or change port in app.py line ~180: `app.run(port=5001)`

#### Issue: Permission Denied when running venv
**Solution**:
Run PowerShell as Administrator or:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Quick Reference - Key Commands

| Command | Purpose |
|---------|---------|
| `python --version` | Check Python version |
| `pip install -r requirements.txt` | Install all dependencies |
| `python app.py` | Start the Flask application |
| `mongod` | Start MongoDB server |
| `venv\Scripts\activate` | Activate virtual environment |
| `deactivate` | Deactivate virtual environment |

### Project Structure

```
C:\Users\YourUsername\OneDrive\Desktop\contactbk\
├── app.py                    # Main application (Run this!)
├── requirements.txt          # Dependencies
├── README.md                 # Full documentation
├── QUICKSTART.md             # This file
└── templates/                # HTML files
    ├── index.html           # Homepage
    ├── add_contact.html     # Add contact form
    ├── contacts.html        # View all contacts
    ├── search.html          # Search page
    ├── favorites.html       # Favorites page
    ├── edit_contact.html    # Edit form
    ├── 404.html             # Not found page
    └── 500.html             # Error page
```

### Deactivating Virtual Environment

When done, type:
```powershell
deactivate
```

The `(venv)` prefix will disappear from your terminal.

### Next Steps

1. ✅ Run the application
2. 📇 Click "Add Contact" and add some test contacts
3. 📋 View your contacts in the table
4. 🔍 Try searching
5. ⭐ Add some to favorites
6. ✏️ Edit a contact
7. 🗑️ Delete a contact

### Need Help?

Check the detailed README.md file for:
- Feature explanations
- Database schema
- Route documentation
- Troubleshooting guide
- Future enhancements

---

**Happy Contact Managing! 📇**
