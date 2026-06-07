from src.database import db
from src.models import Task, User, Category
from datetime import datetime
from src.utils.helpers import VALID_STATUSES, MIN_TITLE_LENGTH, MAX_TITLE_LENGTH


class TaskController:

    @staticmethod
    def list_all_tasks():
        """Listar todas as tasks com eager loading de relações."""
        tasks = Task.query.options(
            db.joinedload(Task.user),
            db.joinedload(Task.category)
        ).all()
        return [task.to_dict() for task in tasks]

    @staticmethod
    def get_task_by_id(task_id):
        """Obter uma task pelo ID."""
        task = Task.query.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} não encontrada")
        return task.to_dict()

    @staticmethod
    def create_task(data):
        """Criar uma nova task com validação."""
        title = data.get('title', '').strip()
        if not title:
            raise ValueError("Título é obrigatório")
        if len(title) < MIN_TITLE_LENGTH:
            raise ValueError(f"Título deve ter no mínimo {MIN_TITLE_LENGTH} caracteres")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValueError(f"Título não pode exceder {MAX_TITLE_LENGTH} caracteres")

        description = data.get('description', '')
        status = data.get('status', 'pending')
        if status not in VALID_STATUSES:
            raise ValueError(f"Status inválido. Válidos: {', '.join(VALID_STATUSES)}")

        priority = int(data.get('priority', 3))
        if priority < 1 or priority > 5:
            raise ValueError("Prioridade deve estar entre 1 e 5")

        user_id = data.get('user_id')
        if user_id:
            user = User.query.get(user_id)
            if not user:
                raise ValueError("Usuário não encontrado")

        category_id = data.get('category_id')
        if category_id:
            cat = Category.query.get(category_id)
            if not cat:
                raise ValueError("Categoria não encontrada")

        task = Task(
            title=title,
            description=description,
            status=status,
            priority=priority,
            user_id=user_id,
            category_id=category_id
        )

        due_date = data.get('due_date')
        if due_date:
            try:
                task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
            except ValueError:
                raise ValueError("Formato de data inválido. Use YYYY-MM-DD")

        tags = data.get('tags')
        if tags:
            task.tags = ','.join(tags) if isinstance(tags, list) else tags

        db.session.add(task)
        db.session.commit()
        return task.to_dict()

    @staticmethod
    def update_task(task_id, data):
        """Atualizar uma task existente."""
        task = Task.query.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} não encontrada")

        if 'title' in data:
            title = data['title'].strip()
            if not title:
                raise ValueError("Título não pode ser vazio")
            if len(title) < MIN_TITLE_LENGTH or len(title) > MAX_TITLE_LENGTH:
                raise ValueError(f"Título deve ter entre {MIN_TITLE_LENGTH} e {MAX_TITLE_LENGTH} caracteres")
            task.title = title

        if 'description' in data:
            task.description = data['description']

        if 'status' in data:
            if data['status'] not in VALID_STATUSES:
                raise ValueError(f"Status inválido. Válidos: {', '.join(VALID_STATUSES)}")
            task.status = data['status']

        if 'priority' in data:
            priority = int(data['priority'])
            if priority < 1 or priority > 5:
                raise ValueError("Prioridade deve estar entre 1 e 5")
            task.priority = priority

        if 'user_id' in data:
            user_id = data['user_id']
            if user_id:
                user = User.query.get(user_id)
                if not user:
                    raise ValueError("Usuário não encontrado")
            task.user_id = user_id

        if 'category_id' in data:
            cat_id = data['category_id']
            if cat_id:
                cat = Category.query.get(cat_id)
                if not cat:
                    raise ValueError("Categoria não encontrada")
            task.category_id = cat_id

        if 'due_date' in data:
            if data['due_date']:
                try:
                    task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
                except ValueError:
                    raise ValueError("Formato de data inválido. Use YYYY-MM-DD")
            else:
                task.due_date = None

        if 'tags' in data:
            tags = data['tags']
            task.tags = ','.join(tags) if isinstance(tags, list) else tags

        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task.to_dict()

    @staticmethod
    def delete_task(task_id):
        """Deletar uma task."""
        task = Task.query.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} não encontrada")

        db.session.delete(task)
        db.session.commit()
        return {'message': 'Task deletada com sucesso'}

    @staticmethod
    def search_tasks(query='', status='', priority='', user_id=''):
        """Buscar tasks com filtros."""
        tasks_query = Task.query

        if query:
            tasks_query = tasks_query.filter(
                db.or_(
                    Task.title.like(f'%{query}%'),
                    Task.description.like(f'%{query}%')
                )
            )

        if status:
            tasks_query = tasks_query.filter(Task.status == status)

        if priority:
            tasks_query = tasks_query.filter(Task.priority == int(priority))

        if user_id:
            tasks_query = tasks_query.filter(Task.user_id == int(user_id))

        results = tasks_query.all()
        return [task.to_dict() for task in results]

    @staticmethod
    def get_task_stats():
        """Gerar estatísticas de tasks."""
        total = Task.query.count()
        pending = Task.query.filter_by(status='pending').count()
        in_progress = Task.query.filter_by(status='in_progress').count()
        done = Task.query.filter_by(status='done').count()
        cancelled = Task.query.filter_by(status='cancelled').count()

        all_tasks = Task.query.all()
        overdue_count = sum(1 for t in all_tasks if t.is_overdue())

        return {
            'total': total,
            'pending': pending,
            'in_progress': in_progress,
            'done': done,
            'cancelled': cancelled,
            'overdue': overdue_count,
            'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
        }
