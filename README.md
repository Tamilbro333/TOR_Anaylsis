# TOR Network Analysis Dashboard

## Project Overview
A comprehensive real-time web-based dashboard for law enforcement to analyze, correlate, and visualize TOR network traffic for deanonymization purposes. The system integrates multiple data sources, ML models, and forensic tools to provide actionable intelligence.

## Features
- **Real-time TOR Traffic Monitoring**: Live packet capture and analysis
- **Correlation Engine**: Entry-Exit node timing attack implementation
- **ML-Powered Classification**: LSTM model for TOR vs Non-TOR traffic detection
- **Interactive Visualization**: Force-directed network graphs with real-time updates
- **Forensic Analysis Tools**: PCAP analysis, memory forensics, TLS fingerprinting
- **Investigation Management**: Case tracking, report generation, and evidence export

## Technology Stack
- **Frontend**: React.js, TypeScript, D3.js, Tailwind CSS
- **Backend**: Python FastAPI, Celery, Redis
- **ML**: TensorFlow/PyTorch, Scikit-learn
- **Database**: PostgreSQL, TimescaleDB, MongoDB
- **Infrastructure**: Docker, Kubernetes, Nginx

## Project Structure
```
.
├── backend/                 # Python FastAPI backend
├── frontend/               # React.js frontend
├── ml-pipeline/            # Machine learning models and training
├── data-processing/        # Traffic analysis and correlation
├── database/               # Database schemas and migrations
├── docker/                 # Docker configurations
└── docs/                   # Documentation
```

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.9+
- Node.js 16+
- CUDA-capable GPU (recommended for ML)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd TN_police_Hackathon

# Set up environment variables
cp .env.example .env

# Start services with Docker Compose
docker-compose up -d

# Access the dashboard
# Frontend: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Development Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

### ML Pipeline
```bash
cd ml-pipeline
pip install -r requirements.txt
python train_lstm.py
```

## Security & Compliance
- Role-based access control (RBAC)
- JWT token authentication with MFA support
- AES-256 encryption at rest, TLS 1.3 in transit
- Audit logging with tamper-evident logs
- GDPR/CCPA compliance features

## License
[Specify License]

## Contributing
[Contributing Guidelines]

## Contact
[Contact Information]
