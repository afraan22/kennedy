import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env if present
load_dotenv(BASE_DIR / '.env')

class Config:
    """Base application configuration."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'ecoretro-production-secret-key-2026')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Database: SQLite default with fallback or MySQL from DATABASE_URL
    DATABASE_URL = os.getenv('DATABASE_URL')
    if DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'ecoretro.db'}"
    
    # Upload settings
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', str(BASE_DIR / 'uploads'))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16 MB max
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp', 'tiff'}

    # AI / Model paths
    MODEL_PATH = os.getenv('MODEL_PATH', str(BASE_DIR / 'models' / 'trained' / 'ecoretro_model.pth'))
    MODEL_METADATA_PATH = os.getenv('MODEL_METADATA_PATH', str(BASE_DIR / 'models' / 'trained' / 'model_metadata.json'))
    DEVICE = os.getenv('DEVICE', 'cuda') # auto-detected in ai_service

    # Reports output folder
    REPORTS_FOLDER = str(BASE_DIR / 'reports_generated')

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

class ProductionConfig(Config):
    DEBUG = False

config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
