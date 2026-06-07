from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime
from src.config import Config
from src.database import db, init_db
from src.routes import task_bp, user_bp, report_bp
from src.middlewares import register_error_handlers


def create_app(config_class=Config):
    """Factory function para criar a aplicação Flask."""
    app = Flask(__name__)

    # Carregar configurações
    app.config.from_object(config_class)

    # Inicializar extensões
    db.init_app(app)
    CORS(app, origins=app.config.get('CORS_ORIGINS', '*'))

    # Registrar blueprints
    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)

    # Registrar middleware de erro
    register_error_handlers(app)

    # Health check
    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'timestamp': str(datetime.utcnow())}), 200

    # Index
    @app.route('/')
    def index():
        return jsonify({'message': 'Task Manager API', 'version': '1.0'}), 200

    # Inicializar banco de dados
    with app.app_context():
        init_db(app)

    return app


app = create_app()

if __name__ == '__main__':
    app.run(
        debug=app.config['DEBUG'],
        host='0.0.0.0',
        port=app.config['PORT']
    )
