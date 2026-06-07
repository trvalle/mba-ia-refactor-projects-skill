from flask import jsonify
import logging

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    """Registrar tratadores de erro globais."""

    @app.errorhandler(ValueError)
    def handle_value_error(error):
        """Tratar erros de validação."""
        return jsonify({'error': str(error), 'type': 'validation_error'}), 400

    @app.errorhandler(KeyError)
    def handle_key_error(error):
        """Tratar campos faltantes."""
        return jsonify({'error': f"Campo obrigatório faltando: {str(error)}", 'type': 'missing_field'}), 400

    @app.errorhandler(404)
    def handle_not_found(error):
        """Tratar recurso não encontrado."""
        return jsonify({'error': 'Recurso não encontrado', 'type': 'not_found'}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Tratar método HTTP não permitido."""
        return jsonify({'error': 'Método HTTP não permitido', 'type': 'method_not_allowed'}), 405

    @app.errorhandler(500)
    def handle_server_error(error):
        """Tratar erros internos do servidor."""
        logger.error(f"Erro interno do servidor: {error}", exc_info=True)
        return jsonify({'error': 'Erro interno do servidor', 'type': 'internal_error'}), 500

    @app.errorhandler(Exception)
    def handle_generic_error(error):
        """Tratar erros genéricos não previstos."""
        logger.error(f"Erro não tratado: {error}", exc_info=True)
        return jsonify({'error': 'Erro interno do servidor', 'type': 'internal_error'}), 500
