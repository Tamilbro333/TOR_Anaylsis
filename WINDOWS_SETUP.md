# Running Without Docker - Windows Setup

## Issue
Docker Desktop's WSL integration is not working properly. Let's run the project components directly on Windows.

## ✅ What's Already Running
- **Frontend**: http://localhost:3000 (React app is live!)

## 🚀 Quick Start Without Docker

### Option 1: Use the Frontend Only (Demo Mode)
The frontend is already running and fully functional for UI exploration:
- Dashboard with network visualizations
- Analysis interface
- Case management
- Reports section

**Note**: API calls will show loading states since backend isn't connected.

### Option 2: Manual Backend Setup (Full Functionality)

#### Step 1: Install Python
1. Download Python 3.11: https://www.python.org/downloads/
2. During installation, CHECK "Add Python to PATH"
3. Verify: `python --version`

#### Step 2: Install Databases

**PostgreSQL** (Required for data storage):
```powershell
# Download and install from:
# https://www.postgresql.org/download/windows/
# During setup:
# - Password: change_me_in_production
# - Port: 5432
# - Remember your password!
```

**MongoDB** (Required for forensic data):
```powershell
# Download and install from:
# https://www.mongodb.com/try/download/community
# Choose "Complete" installation
# Install as Windows Service
```

**Redis** (Required for caching):
```powershell
# Download Redis for Windows:
# https://github.com/microsoftarchive/redis/releases
# Or use Memurai (Redis alternative for Windows):
# https://www.memurai.com/get-memurai
```

#### Step 3: Setup Backend

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt

# Update .env file with your database passwords

# Run the backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Step 4: Access Everything

- **Frontend**: http://localhost:3000 (already running)
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🔧 Troubleshooting Docker

If you want to fix Docker Desktop instead:

### 1. Check WSL Status
```powershell
wsl --status
wsl --update
```

### 2. Restart Docker Desktop
- Open Docker Desktop from Start Menu
- Click Settings (gear icon)
- Go to "Resources" → "WSL Integration"
- Enable integration with your WSL distro
- Click "Apply & Restart"

### 3. Reset Docker Desktop
- Settings → Troubleshoot → "Reset to factory defaults"
- Restart your computer
- Start Docker Desktop again

### 4. Check Docker Service
```powershell
# In PowerShell as Administrator
Restart-Service com.docker.service
```

## 📊 Current Project Status

✅ **Fully Created**:
- Complete React frontend with visualizations
- FastAPI backend with 9 API modules
- LSTM ML model for traffic classification
- Correlation engine for timing attacks
- Database schemas (PostgreSQL + MongoDB)
- Data processing pipeline
- Complete documentation

✅ **Running Now**:
- Frontend dashboard at http://localhost:3000

⏸️ **Pending**:
- Backend API (needs Python + databases)
- ML inference server (needs TensorFlow)
- Databases (needs installation)

## 💡 Recommendation

**For Quick Demo**: Just use the frontend at http://localhost:3000 to explore the beautiful UI!

**For Full System**: Install Python first, then databases, then run backend manually.

**For Production**: Fix Docker Desktop (follow troubleshooting steps above).

---

**Next Steps**: Let me know if you want to:
1. Fix Docker Desktop issues
2. Install Python and run manually
3. Just explore the frontend for now
