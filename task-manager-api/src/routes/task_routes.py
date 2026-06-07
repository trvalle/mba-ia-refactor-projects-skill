from flask import Blueprint, request, jsonify
from src.controllers import TaskController

task_bp = Blueprint('tasks', __name__)


@task_bp.route('/tasks', methods=['GET'])
def list_tasks():
    """Listar todas as tarefas."""
    tasks = TaskController.list_all_tasks()
    return jsonify(tasks), 200


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Obter uma tarefa pelo ID."""
    task = TaskController.get_task_by_id(task_id)
    return jsonify(task), 200


@task_bp.route('/tasks', methods=['POST'])
def create_task():
    """Criar uma nova tarefa."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    task = TaskController.create_task(data)
    return jsonify(task), 201


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Atualizar uma tarefa existente."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Body JSON obrigatório'}), 400

    task = TaskController.update_task(task_id, data)
    return jsonify(task), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Deletar uma tarefa."""
    result = TaskController.delete_task(task_id)
    return jsonify(result), 200


@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    """Buscar tarefas com filtros."""
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')

    results = TaskController.search_tasks(query, status, priority, user_id)
    return jsonify(results), 200


@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    """Obter estatísticas de tarefas."""
    stats = TaskController.get_task_stats()
    return jsonify(stats), 200
