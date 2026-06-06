from flask import Blueprint, request, jsonify
from src.controllers import PedidoController
from src.models import RelatorioModel
from src.middlewares import validate_json_body

pedido_bp = Blueprint('pedidos', __name__, url_prefix='/pedidos')

@pedido_bp.route('/', methods=['GET'])
def listar_todos():
    pedidos = PedidoController.listar_todos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200

@pedido_bp.route('/usuario/<int:usuario_id>', methods=['GET'])
def listar_usuario(usuario_id):
    pedidos = PedidoController.listar_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200

@pedido_bp.route('/', methods=['POST'])
@validate_json_body
def criar():
    dados = request.get_json()
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    resultado = PedidoController.criar(usuario_id, itens)
    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso"
    }), 201

@pedido_bp.route('/<int:pedido_id>/status', methods=['PUT'])
@validate_json_body
def atualizar_status(pedido_id):
    dados = request.get_json()
    novo_status = dados.get("status", "")

    PedidoController.atualizar_status(pedido_id, novo_status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200

relatorio_bp = Blueprint('relatorios', __name__, url_prefix='/relatorios')

@relatorio_bp.route('/vendas', methods=['GET'])
def relatorio_vendas():
    relatorio = RelatorioModel.gerar_vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200
