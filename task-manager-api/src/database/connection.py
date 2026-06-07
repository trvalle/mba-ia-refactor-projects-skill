from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_db(app):
    """Inicializa a conexão com banco de dados."""
    with app.app_context():
        db.create_all()
