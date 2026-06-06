from flask import Blueprint, request, jsonify
from src.controllers import UsuarioController
from src.middlewares import validate_json_body

usuario_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@usuario_bp.route('/', methods=['GET'])
def listar():
    usuarios = UsuarioController.listar()
    return jsonify({"dados": usuarios, "sucesso": True}), 200

@usuario_bp.route('/<int:usuario_id>', methods=['GET'])
def obter(usuario_id):
    usuario = UsuarioController.obter(usuario_id)
    return jsonify({"dados": usuario, "sucesso": True}), 200

@usuario_bp.route('/', methods=['POST'])
@validate_json_body
def criar():
    dados = request.get_json()
    usuario = UsuarioController.criar(dados)
    return jsonify({"dados": usuario, "sucesso": True}), 201

usuario_auth_bp = Blueprint('auth', __name__)

@usuario_auth_bp.route('/login', methods=['POST'])
@validate_json_body
def login():
    dados = request.get_json()
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    usuario = UsuarioController.autenticar(email, senha)
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
