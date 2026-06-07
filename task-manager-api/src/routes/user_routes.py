from flask import Blueprint, request, jsonify
from src.controllers import UserController

user_bp = Blueprint('users', __name__)


@user_bp.route('/users', methods=['GET'])
def list_users():
    """Listar todos os usuários."""
    users = UserController.list_all_users()
    return jsonify(users), 200


@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Obter um usuário pelo ID."""
    user = UserController.get_user_by_id(user_id)
    return jsonify(user), 200


@user_bp.route('/users', methods=['POST'])
def create_user():
    """Criar um novo usuário."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    user = UserController.create_user(data)
    return jsonify(user), 201


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Atualizar um usuário existente."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    user = UserController.update_user(user_id, data)
    return jsonify(user), 200


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Deletar um usuário."""
    result = UserController.delete_user(user_id)
    return jsonify(result), 200


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    """Obter todas as tarefas de um usuário."""
    tasks = UserController.get_user_tasks(user_id)
    return jsonify(tasks), 200


@user_bp.route('/login', methods=['POST'])
def login():
    """Autenticar um usuário."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    result = UserController.authenticate(data.get('email'), data.get('password'))
    return jsonify(result), 200
