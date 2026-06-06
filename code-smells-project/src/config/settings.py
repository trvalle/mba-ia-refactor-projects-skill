import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-change-in-prod')
    DATABASE_URL = os.environ.get('DATABASE_URL', 'loja.db')
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
