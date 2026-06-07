from src.database import db
from src.models import User, Task
from src.utils.helpers import validate_email, MIN_PASSWORD_LENGTH, VALID_ROLES
import re


class UserController:

    @staticmethod
    def list_all_users():
        """Listar todos os usuários com contagem de tarefas."""
        users = User.query.all()
        result = []
        for user in users:
            user_data = user.to_dict()
            user_data['task_count'] = len(user.tasks)
            result.append(user_data)
        return result

    @staticmethod
    def get_user_by_id(user_id):
        """Obter um usuário pelo ID com suas tarefas."""
        user = User.query.get(user_id)
        if not user:
            raise ValueError(f"Usuário {user_id} não encontrado")
        user_data = user.to_dict()
        user_data['tasks'] = [task.to_dict() for task in user.tasks]
        return user_data

    @staticmethod
    def create_user(data):
        """Criar um novo usuário com validação."""
        name = data.get('name', '').strip()
        if not name:
            raise ValueError("Nome é obrigatório")

        email = data.get('email', '').strip()
        if not email:
            raise ValueError("Email é obrigatório")
        if not validate_email(email):
            raise ValueError("Email inválido")

        existing = User.query.filter_by(email=email).first()
        if existing:
            raise ValueError("Email já cadastrado")

        password = data.get('password')
        if not password:
            raise ValueError("Senha é obrigatória")
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ValueError(f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres")

        role = data.get('role', 'user')
        if role not in VALID_ROLES:
            raise ValueError(f"Role inválido. Válidos: {', '.join(VALID_ROLES)}")

        user = User(name=name, email=email, role=role)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()
        return user.to_dict()

    @staticmethod
    def update_user(user_id, data):
        """Atualizar um usuário existente."""
        user = User.query.get(user_id)
        if not user:
            raise ValueError(f"Usuário {user_id} não encontrado")

        if 'name' in data:
            name = data['name'].strip()
            if name:
                user.name = name

        if 'email' in data:
            email = data['email'].strip()
            if not validate_email(email):
                raise ValueError("Email inválido")
            existing = User.query.filter_by(email=email).first()
            if existing and existing.id != user_id:
                raise ValueError("Email já cadastrado")
            user.email = email

        if 'password' in data:
            password = data['password']
            if len(password) < MIN_PASSWORD_LENGTH:
                raise ValueError(f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres")
            user.set_password(password)

        if 'role' in data:
            role = data['role']
            if role not in VALID_ROLES:
                raise ValueError(f"Role inválido. Válidos: {', '.join(VALID_ROLES)}")
            user.role = role

        if 'active' in data:
            user.active = data['active']

        db.session.commit()
        return user.to_dict()

    @staticmethod
    def delete_user(user_id):
        """Deletar um usuário e suas tarefas."""
        user = User.query.get(user_id)
        if not user:
            raise ValueError(f"Usuário {user_id} não encontrado")

        tasks = Task.query.filter_by(user_id=user_id).all()
        for task in tasks:
            db.session.delete(task)

        db.session.delete(user)
        db.session.commit()
        return {'message': 'Usuário deletado com sucesso'}

    @staticmethod
    def get_user_tasks(user_id):
        """Obter todas as tarefas de um usuário."""
        user = User.query.get(user_id)
        if not user:
            raise ValueError(f"Usuário {user_id} não encontrado")
        return [task.to_dict() for task in user.tasks]

    @staticmethod
    def authenticate(email, password):
        """Autenticar um usuário."""
        if not email or not password:
            raise ValueError("Email e senha são obrigatórios")

        user = User.query.filter_by(email=email).first()
        if not user:
            raise ValueError("Credenciais inválidas")

        if not user.check_password(password):
            raise ValueError("Credenciais inválidas")

        if not user.active:
            raise ValueError("Usuário inativo")

        return {
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'token': f'fake-jwt-token-{user.id}'
        }
