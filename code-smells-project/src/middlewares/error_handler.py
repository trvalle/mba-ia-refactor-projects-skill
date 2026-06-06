from flask import jsonify
import logging

logger = logging.getLogger(__name__)

def register_error_handlers(app):
    @app.errorhandler(ValueError)
    def handle_value_error(error):
        return jsonify({"erro": str(error), "tipo": "validation_error"}), 400

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"erro": "Recurso não encontrado"}), 404

    @app.errorhandler(500)
    def handle_server_error(error):
        logger.error(f"Erro interno do servidor: {error}", exc_info=True)
        return jsonify({"erro": "Erro interno do servidor"}), 500

    @app.errorhandler(Exception)
    def handle_generic_error(error):
        logger.error(f"Erro não tratado: {error}", exc_info=True)
        return jsonify({"erro": "Erro interno do servidor"}), 500
