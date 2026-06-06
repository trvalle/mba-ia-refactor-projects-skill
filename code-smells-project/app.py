from flask import Flask, jsonify
from src.config.settings import Config
from src.database import get_db, close_db
from src.middlewares import register_error_handlers, setup_cors
from src.routes import produto_bp, usuario_bp, pedido_bp
from src.routes.usuario_routes import usuario_auth_bp
from src.routes.pedido_routes import relatorio_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    setup_cors(app)
    register_error_handlers(app)

    app.register_blueprint(produto_bp)
    app.register_blueprint(usuario_bp)
    app.register_blueprint(usuario_auth_bp)
    app.register_blueprint(pedido_bp)
    app.register_blueprint(relatorio_bp)

    app.teardown_appcontext(lambda e: close_db(e))

    @app.route("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "login": "/login",
                "pedidos": "/pedidos",
                "relatorios": "/relatorios/vendas",
                "health": "/health"
            }
        }), 200

    @app.route("/health", methods=["GET"])
    def health_check():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM produtos")
        produtos = cursor.fetchone()["count"]
        cursor.execute("SELECT COUNT(*) as count FROM usuarios")
        usuarios = cursor.fetchone()["count"]
        cursor.execute("SELECT COUNT(*) as count FROM pedidos")
        pedidos = cursor.fetchone()["count"]

        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": produtos,
                "usuarios": usuarios,
                "pedidos": pedidos
            },
            "versao": "1.0.0"
        }), 200

    return app

if __name__ == "__main__":
    app = create_app()
    get_db()
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print(f"Rodando em http://localhost:{Config.PORT}")
    print("=" * 50)
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
