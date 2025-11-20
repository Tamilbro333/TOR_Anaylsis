from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "TOR Network Analysis Dashboard"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:80"]
    
    # Database - PostgreSQL
    DATABASE_URL: str
    
    # Database - MongoDB
    MONGO_URL: str
    
    # Redis
    REDIS_URL: str
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    # Machine Learning
    ML_MODEL_PATH: str = "./models"
    BATCH_SIZE: int = 32
    
    # TOR Network
    TOR_METRICS_API: str = "https://metrics.torproject.org"
    TOR_RELAY_UPDATE_INTERVAL: int = 300
    
    # Packet Capture
    PCAP_STORAGE_PATH: str = "./data/pcaps"
    MAX_PCAP_SIZE_MB: int = 1000
    
    # Correlation Engine
    CORRELATION_WINDOW_MS: int = 100
    CORRELATION_CONFIDENCE_THRESHOLD: float = 0.8
    
    # Security
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE_PATH: str = "./logs"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
