from flask import Blueprint, request, jsonify
from src.controllers import ReportController

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    """Gerar relatório de resumo geral."""
    report = ReportController.get_summary_report()
    return jsonify(report), 200


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    """Gerar relatório para um usuário específico."""
    report = ReportController.get_user_report(user_id)
    return jsonify(report), 200


@report_bp.route('/categories', methods=['GET'])
def get_categories():
    """Listar todas as categorias."""
    categories = ReportController.list_categories()
    return jsonify(categories), 200


@report_bp.route('/categories', methods=['POST'])
def create_category():
    """Criar uma nova categoria."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    category = ReportController.create_category(data)
    return jsonify(category), 201


@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    """Atualizar uma categoria existente."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    category = ReportController.update_category(cat_id, data)
    return jsonify(category), 200


@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    """Deletar uma categoria."""
    result = ReportController.delete_category(cat_id)
    return jsonify(result), 200
