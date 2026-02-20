import os
from datetime import timedelta
from pathlib import Path

# Get base directory
basedir = Path(__file__).parent.parent.absolute()

class Config:
    """Base configuration"""

    # Flask Core
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Database Configuration
    # SQLite by default (for development and free deployment)
    # Can switch to PostgreSQL by setting DATABASE_URL environment variable
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f'sqlite:///{os.path.join(basedir, "instance", "portfolio.db")}'

    # SQLAlchemy Settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set True for SQL query debugging

    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(
        seconds=int(os.environ.get('SESSION_LIFETIME', 86400))  # 24 hours default
    )
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Zerodha Configuration
    ZERODHA_API_KEY = os.environ.get('ZERODHA_API_KEY')
    ZERODHA_API_SECRET = os.environ.get('ZERODHA_API_SECRET')
    ZERODHA_REDIRECT_URL = os.environ.get('ZERODHA_REDIRECT_URL', 'http://localhost:5000/zerodha/callback')

    # Gemini AI Configuration
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

    # Cache Configuration
    CACHE_DURATION = int(os.environ.get('CACHE_DURATION', 300))  # 5 minutes default

    # Performance Settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    JSON_SORT_KEYS = False  # Faster JSON serialization


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True  # Show SQL queries in development


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_ECHO = False

    # Ensure secret key is set in production
    @classmethod
    def init_app(cls, app):
        if not os.environ.get('SECRET_KEY'):
            raise ValueError("SECRET_KEY environment variable must be set in production")


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}