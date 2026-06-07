import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuração centralizada da aplicação."""

    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-insecure'
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    TESTING = False
    PORT = int(os.environ.get('PORT', 5000))

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///tasks.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Email
    EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
    EMAIL_USER = os.environ.get('EMAIL_USER')
    EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')

    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')

    # Application
    JSON_SORT_KEYS = False
