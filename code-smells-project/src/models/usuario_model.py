from src.database import get_db

class UsuarioModel:
    @staticmethod
    def find_all():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, nome, email, tipo, criado_em FROM usuarios")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def find_by_id(usuario_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?",
            (usuario_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def find_by_email(email):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE email = ?",
            (email,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def authenticate(email, senha):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT id, nome, email, tipo FROM usuarios WHERE email = ? AND senha = ?",
            (email, senha)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def create(nome, email, senha, tipo="cliente"):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha, tipo)
        )
        db.commit()
        return cursor.lastrowid
