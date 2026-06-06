from flask_cors import CORS
from src.config.settings import Config

def setup_cors(app):
    origins = [origin.strip() for origin in Config.CORS_ORIGINS]

    if origins == ['*']:
        CORS(app)
    else:
        CORS(app, origins=origins)
