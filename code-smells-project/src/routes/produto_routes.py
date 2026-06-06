from flask import Blueprint, request, jsonify
from src.controllers import ProdutoController
from src.middlewares import validate_json_body

produto_bp = Blueprint('produtos', __name__, url_prefix='/produtos')

@produto_bp.route('/', methods=['GET'])
def listar():
    produtos = ProdutoController.listar()
    return jsonify({"dados": produtos, "sucesso": True}), 200

@produto_bp.route('/busca', methods=['GET'])
def buscar():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria", None)
    preco_min = request.args.get("preco_min", None)
    preco_max = request.args.get("preco_max", None)

    resultados = ProdutoController.buscar(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

@produto_bp.route('/<int:produto_id>', methods=['GET'])
def obter(produto_id):
    produto = ProdutoController.obter(produto_id)
    return jsonify({"dados": produto, "sucesso": True}), 200

@produto_bp.route('/', methods=['POST'])
@validate_json_body
def criar():
    dados = request.get_json()
    produto = ProdutoController.criar(dados)
    return jsonify({"dados": produto, "sucesso": True, "mensagem": "Produto criado"}), 201

@produto_bp.route('/<int:produto_id>', methods=['PUT'])
@validate_json_body
def atualizar(produto_id):
    dados = request.get_json()
    ProdutoController.atualizar(produto_id, dados)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

@produto_bp.route('/<int:produto_id>', methods=['DELETE'])
def deletar(produto_id):
    ProdutoController.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
