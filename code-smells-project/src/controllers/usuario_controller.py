from src.models import UsuarioModel

class UsuarioController:
    @staticmethod
    def listar():
        return UsuarioModel.find_all()

    @staticmethod
    def obter(usuario_id):
        usuario = UsuarioModel.find_by_id(usuario_id)
        if not usuario:
            raise ValueError("Usuário não encontrado")
        return usuario

    @staticmethod
    def criar(dados):
        nome = dados.get("nome", "").strip()
        email = dados.get("email", "").strip()
        senha = dados.get("senha", "").strip()

        if not nome or not email or not senha:
            raise ValueError("Nome, email e senha são obrigatórios")

        if len(nome) < 2:
            raise ValueError("Nome muito curto")

        usuario_existente = UsuarioModel.find_by_email(email)
        if usuario_existente:
            raise ValueError("Email já cadastrado")

        usuario_id = UsuarioModel.create(nome, email, senha)
        return {"id": usuario_id, "nome": nome, "email": email}

    @staticmethod
    def autenticar(email, senha):
        email = email.strip() if email else ""
        senha = senha.strip() if senha else ""

        if not email or not senha:
            raise ValueError("Email e senha são obrigatórios")

        usuario = UsuarioModel.authenticate(email, senha)
        if not usuario:
            raise ValueError("Email ou senha inválidos")

        return usuario
