# TOR Network Analysis Dashboard - Setup Instructions

## Current System Status

✅ **Project Created**: All components successfully generated
✅ **Node.js**: v22.20.0 installed
⚠️ **Docker**: Not installed (required for full stack)
⚠️ **Python**: Not installed (required for backend and ML)

## What Has Been Created

### 1. Backend API (FastAPI)
- Location: `backend/`
- 9 REST API endpoints modules
- JWT authentication
- Database models and services
- **Requires**: Python 3.9+, PostgreSQL, MongoDB, Redis

### 2. Frontend Dashboard (React + TypeScript)
- Location: `frontend/`
- Interactive dashboard with D3.js visualizations
- Real-time monitoring interface
- **Currently Installing**: npm dependencies

### 3. ML Pipeline (TensorFlow/PyTorch)
- Location: `ml-pipeline/`
- LSTM classifier for TOR traffic
- Feature extraction tools
- Training and inference scripts
- **Requires**: Python 3.9+, TensorFlow 2.15+

### 4. Data Processing
- Location: `data-processing/`
- PCAP parser
- Correlation engine
- TLS fingerprinting
- **Requires**: Python 3.9+, Scapy

### 5. Database Schemas
- Location: `database/`
- PostgreSQL schema with TimescaleDB
- MongoDB collections
- Sample data

### 6. Documentation
- `README.md` - Project overview
- `docs/API.md` - API documentation
- `docs/DEPLOYMENT.md` - Deployment guide

## Installation Requirements

### Option 1: Docker (Recommended)
1. Install Docker Desktop for Windows from: https://www.docker.com/products/docker-desktop
2. Run: `docker-compose up -d`
3. Access:
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Manual Installation

#### Install Python 3.9+
1. Download from: https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"

#### Install Backend Dependencies
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

#### Install Frontend Dependencies (In Progress)
```powershell
cd frontend
npm install
npm start
```

#### Install Databases
- PostgreSQL 14+: https://www.postgresql.org/download/windows/
- MongoDB 6.0+: https://www.mongodb.com/try/download/community
- Redis: https://redis.io/download

## Quick Start (Once Dependencies are Installed)

### With Docker:
```powershell
docker-compose up -d
```

### Without Docker:

1. **Start Databases** (separate terminals):
```powershell
# PostgreSQL service should be running
# MongoDB service should be running
# Redis service should be running
```

2. **Start Backend** (new terminal):
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

3. **Start Frontend** (new terminal):
```powershell
cd frontend
npm start
```

4. **Access Applications**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Project Features

### ✅ Implemented
- Real-time TOR traffic monitoring interface
- LSTM ML model for traffic classification
- Entry-Exit node correlation engine
- Interactive network visualization (D3.js)
- Investigation case management
- PCAP file upload and analysis
- Report generation system
- JWT authentication
- PostgreSQL + TimescaleDB schemas
- MongoDB forensic artifact storage
- Comprehensive API documentation

### 🎯 Performance Targets
- ML Classification: 90%+ accuracy
- Correlation Detection: 80%+ confidence
- Packet Processing: 10,000 packets/sec
- Real-time WebSocket updates

## Current Status

🔄 **Frontend**: Installing dependencies...
⏸️ **Backend**: Waiting for Python installation
⏸️ **ML Pipeline**: Waiting for Python + TensorFlow
⏸️ **Databases**: Need Docker or manual installation

## Next Steps

1. **Install Docker Desktop** (easiest option)
   - OR install Python 3.9+, PostgreSQL, MongoDB, Redis manually

2. **Wait for frontend installation** to complete

3. **Run the application**:
   - With Docker: `docker-compose up -d`
   - Without Docker: Follow manual steps above

4. **Access the dashboard** at http://localhost:3000

5. **Login** with default credentials:
   - Username: admin
   - Password: admin

## Troubleshooting

### Frontend Installation Issues
```powershell
# Clear cache and reinstall
cd frontend
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
```

### Port Already in Use
```powershell
# Check what's using port 3000
netstat -ano | findstr :3000

# Kill the process (replace PID)
taskkill /PID <PID> /F
```

### Docker Issues
- Ensure Docker Desktop is running
- Check WSL 2 is enabled (Settings > General)
- Restart Docker Desktop

## Support Files

- `.env.example` → `.env` (environment configuration)
- `docker-compose.yml` (orchestration)
- `Makefile` (common commands)
- All component READMEs in subdirectories

---

**Status**: Project created successfully. Waiting for dependency installations to complete.
