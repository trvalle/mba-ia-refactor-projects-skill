from src.database import db
from src.models import Task, User, Category
from datetime import datetime, timedelta


class ReportController:

    @staticmethod
    def get_summary_report():
        """Gerar relatório de resumo geral."""
        total_tasks = Task.query.count()
        total_users = User.query.count()
        total_categories = Category.query.count()

        # Contagem por status
        pending = Task.query.filter_by(status='pending').count()
        in_progress = Task.query.filter_by(status='in_progress').count()
        done = Task.query.filter_by(status='done').count()
        cancelled = Task.query.filter_by(status='cancelled').count()

        # Contagem por prioridade
        priority_counts = {
            'critical': Task.query.filter_by(priority=1).count(),
            'high': Task.query.filter_by(priority=2).count(),
            'medium': Task.query.filter_by(priority=3).count(),
            'low': Task.query.filter_by(priority=4).count(),
            'minimal': Task.query.filter_by(priority=5).count(),
        }

        # Tarefas atrasadas
        all_tasks = Task.query.all()
        overdue_tasks = [
            {
                'id': t.id,
                'title': t.title,
                'due_date': str(t.due_date),
                'days_overdue': (datetime.utcnow() - t.due_date).days
            }
            for t in all_tasks if t.is_overdue()
        ]

        # Atividade recente
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_tasks = Task.query.filter(Task.created_at >= seven_days_ago).count()
        recent_done = Task.query.filter(
            Task.status == 'done',
            Task.updated_at >= seven_days_ago
        ).count()

        # Produtividade por usuário com eager loading
        users = User.query.options(db.joinedload(User.tasks)).all()
        user_stats = []
        for user in users:
            total_user_tasks = len(user.tasks)
            completed = sum(1 for t in user.tasks if t.status == 'done')
            user_stats.append({
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total_user_tasks,
                'completed_tasks': completed,
                'completion_rate': round((completed / total_user_tasks) * 100, 2) if total_user_tasks > 0 else 0
            })

        return {
            'generated_at': str(datetime.utcnow()),
            'overview': {
                'total_tasks': total_tasks,
                'total_users': total_users,
                'total_categories': total_categories,
            },
            'tasks_by_status': {
                'pending': pending,
                'in_progress': in_progress,
                'done': done,
                'cancelled': cancelled,
            },
            'tasks_by_priority': priority_counts,
            'overdue': {
                'count': len(overdue_tasks),
                'tasks': overdue_tasks,
            },
            'recent_activity': {
                'tasks_created_last_7_days': recent_tasks,
                'tasks_completed_last_7_days': recent_done,
            },
            'user_productivity': user_stats,
        }

    @staticmethod
    def get_user_report(user_id):
        """Gerar relatório para um usuário específico."""
        user = User.query.get(user_id)
        if not user:
            raise ValueError(f"Usuário {user_id} não encontrado")

        tasks = user.tasks
        total = len(tasks)
        done = sum(1 for t in tasks if t.status == 'done')
        pending = sum(1 for t in tasks if t.status == 'pending')
        in_progress = sum(1 for t in tasks if t.status == 'in_progress')
        cancelled = sum(1 for t in tasks if t.status == 'cancelled')
        overdue = sum(1 for t in tasks if t.is_overdue())
        high_priority = sum(1 for t in tasks if t.priority <= 2)

        return {
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
            },
            'statistics': {
                'total_tasks': total,
                'done': done,
                'pending': pending,
                'in_progress': in_progress,
                'cancelled': cancelled,
                'overdue': overdue,
                'high_priority': high_priority,
                'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
            }
        }

    @staticmethod
    def list_categories():
        """Listar todas as categorias com contagem de tarefas."""
        categories = Category.query.all()
        result = []
        for category in categories:
            cat_data = category.to_dict()
            cat_data['task_count'] = Task.query.filter_by(category_id=category.id).count()
            result.append(cat_data)
        return result

    @staticmethod
    def create_category(data):
        """Criar uma nova categoria."""
        name = data.get('name', '').strip()
        if not name:
            raise ValueError("Nome é obrigatório")

        category = Category(
            name=name,
            description=data.get('description', ''),
            color=data.get('color', '#000000')
        )

        db.session.add(category)
        db.session.commit()
        return category.to_dict()

    @staticmethod
    def update_category(cat_id, data):
        """Atualizar uma categoria."""
        category = Category.query.get(cat_id)
        if not category:
            raise ValueError(f"Categoria {cat_id} não encontrada")

        if 'name' in data:
            name = data['name'].strip()
            if name:
                category.name = name

        if 'description' in data:
            category.description = data['description']

        if 'color' in data:
            category.color = data['color']

        db.session.commit()
        return category.to_dict()

    @staticmethod
    def delete_category(cat_id):
        """Deletar uma categoria."""
        category = Category.query.get(cat_id)
        if not category:
            raise ValueError(f"Categoria {cat_id} não encontrada")

        db.session.delete(category)
        db.session.commit()
        return {'message': 'Categoria deletada com sucesso'}
