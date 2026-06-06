from src.database import get_db
from collections import defaultdict

DESCONTO_MINIMO_FATURAMENTO = 1000
DESCONTO_MEDIO_FATURAMENTO = 5000
DESCONTO_MAXIMO_FATURAMENTO = 10000
FATOR_DESCONTO_MINIMO = 0.02
FATOR_DESCONTO_MEDIO = 0.05
FATOR_DESCONTO_MAXIMO = 0.1

class PedidoModel:
    @staticmethod
    def create(usuario_id, itens):
        db = get_db()
        cursor = db.cursor()

        total = 0
        for item in itens:
            cursor.execute(
                "SELECT preco, estoque FROM produtos WHERE id = ?",
                (item["produto_id"],)
            )
            produto = cursor.fetchone()
            if produto is None:
                return {"erro": f"Produto {item['produto_id']} não encontrado"}
            if produto["estoque"] < item["quantidade"]:
                return {"erro": f"Estoque insuficiente para produto {item['produto_id']}"}
            total += produto["preco"] * item["quantidade"]

        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, "pendente", total)
        )
        pedido_id = cursor.lastrowid

        for item in itens:
            cursor.execute(
                "SELECT preco FROM produtos WHERE id = ?",
                (item["produto_id"],)
            )
            produto = cursor.fetchone()
            cursor.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"])
            )
            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"])
            )

        db.commit()
        return {"pedido_id": pedido_id, "total": total}

    @staticmethod
    def find_by_user(usuario_id):
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "SELECT id, usuario_id, status, total, criado_em FROM pedidos WHERE usuario_id = ? ORDER BY criado_em DESC",
            (usuario_id,)
        )
        pedidos = cursor.fetchall()
        resultado = []

        for pedido in pedidos:
            p = dict(pedido)
            cursor.execute(
                "SELECT id, produto_id, quantidade, preco_unitario FROM itens_pedido WHERE pedido_id = ?",
                (p["id"],)
            )
            itens = cursor.fetchall()

            p["itens"] = []
            for item in itens:
                cursor.execute(
                    "SELECT nome FROM produtos WHERE id = ?",
                    (item["produto_id"],)
                )
                prod = cursor.fetchone()
                p["itens"].append({
                    "produto_id": item["produto_id"],
                    "produto_nome": prod["nome"] if prod else "Desconhecido",
                    "quantidade": item["quantidade"],
                    "preco_unitario": item["preco_unitario"]
                })
            resultado.append(p)

        return resultado

    @staticmethod
    def find_all():
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT id, usuario_id, status, total, criado_em FROM pedidos ORDER BY criado_em DESC")
        pedidos = cursor.fetchall()
        resultado = []

        for pedido in pedidos:
            p = dict(pedido)
            cursor.execute(
                "SELECT id, produto_id, quantidade, preco_unitario FROM itens_pedido WHERE pedido_id = ?",
                (p["id"],)
            )
            itens = cursor.fetchall()

            p["itens"] = []
            for item in itens:
                cursor.execute(
                    "SELECT nome FROM produtos WHERE id = ?",
                    (item["produto_id"],)
                )
                prod = cursor.fetchone()
                p["itens"].append({
                    "produto_id": item["produto_id"],
                    "produto_nome": prod["nome"] if prod else "Desconhecido",
                    "quantidade": item["quantidade"],
                    "preco_unitario": item["preco_unitario"]
                })
            resultado.append(p)

        return resultado

    @staticmethod
    def update_status(pedido_id, novo_status):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (novo_status, pedido_id)
        )
        db.commit()
        return True
