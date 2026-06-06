from src.models import ProdutoModel

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
NOME_MIN_LENGTH = 2
NOME_MAX_LENGTH = 200

class ProdutoController:
    @staticmethod
    def listar():
        return ProdutoModel.find_all()

    @staticmethod
    def obter(produto_id):
        produto = ProdutoModel.find_by_id(produto_id)
        if not produto:
            raise ValueError("Produto não encontrado")
        return produto

    @staticmethod
    def criar(dados):
        nome = dados.get("nome", "").strip()
        descricao = dados.get("descricao", "").strip()
        preco = dados.get("preco")
        estoque = dados.get("estoque")
        categoria = dados.get("categoria", "geral").strip()

        if not nome:
            raise ValueError("Nome é obrigatório")
        if preco is None:
            raise ValueError("Preço é obrigatório")
        if estoque is None:
            raise ValueError("Estoque é obrigatório")

        if len(nome) < NOME_MIN_LENGTH:
            raise ValueError(f"Nome deve ter pelo menos {NOME_MIN_LENGTH} caracteres")
        if len(nome) > NOME_MAX_LENGTH:
            raise ValueError(f"Nome não pode exceder {NOME_MAX_LENGTH} caracteres")

        try:
            preco = float(preco)
            estoque = int(estoque)
        except (ValueError, TypeError):
            raise ValueError("Preço e estoque devem ser números válidos")

        if preco < 0:
            raise ValueError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValueError("Estoque não pode ser negativo")

        if categoria not in CATEGORIAS_VALIDAS:
            raise ValueError(f"Categoria inválida. Válidas: {', '.join(CATEGORIAS_VALIDAS)}")

        produto_id = ProdutoModel.create(nome, descricao, preco, estoque, categoria)
        return {
            "id": produto_id,
            "nome": nome,
            "descricao": descricao,
            "preco": preco,
            "estoque": estoque,
            "categoria": categoria
        }

    @staticmethod
    def atualizar(produto_id, dados):
        produto = ProdutoModel.find_by_id(produto_id)
        if not produto:
            raise ValueError("Produto não encontrado")

        nome = dados.get("nome", "").strip()
        descricao = dados.get("descricao", "").strip()
        preco = dados.get("preco")
        estoque = dados.get("estoque")
        categoria = dados.get("categoria", "geral").strip()

        if not nome:
            raise ValueError("Nome é obrigatório")
        if preco is None:
            raise ValueError("Preço é obrigatório")
        if estoque is None:
            raise ValueError("Estoque é obrigatório")

        try:
            preco = float(preco)
            estoque = int(estoque)
        except (ValueError, TypeError):
            raise ValueError("Preço e estoque devem ser números válidos")

        if preco < 0:
            raise ValueError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValueError("Estoque não pode ser negativo")

        ProdutoModel.update(produto_id, nome, descricao, preco, estoque, categoria)
        return {"mensagem": "Produto atualizado com sucesso"}

    @staticmethod
    def deletar(produto_id):
        produto = ProdutoModel.find_by_id(produto_id)
        if not produto:
            raise ValueError("Produto não encontrado")

        ProdutoModel.delete(produto_id)
        return {"mensagem": "Produto deletado com sucesso"}

    @staticmethod
    def buscar(termo="", categoria=None, preco_min=None, preco_max=None):
        if preco_min is not None:
            try:
                preco_min = float(preco_min)
            except (ValueError, TypeError):
                raise ValueError("Preço mínimo deve ser um número válido")

        if preco_max is not None:
            try:
                preco_max = float(preco_max)
            except (ValueError, TypeError):
                raise ValueError("Preço máximo deve ser um número válido")

        return ProdutoModel.search(termo, categoria, preco_min, preco_max)
