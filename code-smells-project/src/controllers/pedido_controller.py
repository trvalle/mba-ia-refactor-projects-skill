from src.models import PedidoModel

class PedidoController:
    @staticmethod
    def criar(usuario_id, itens):
        if not usuario_id:
            raise ValueError("Usuario ID é obrigatório")

        if not itens or len(itens) == 0:
            raise ValueError("Pedido deve ter pelo menos 1 item")

        for item in itens:
            if "produto_id" not in item or "quantidade" not in item:
                raise ValueError("Cada item deve ter produto_id e quantidade")

            try:
                item["quantidade"] = int(item["quantidade"])
                if item["quantidade"] <= 0:
                    raise ValueError("Quantidade deve ser maior que zero")
            except (ValueError, TypeError):
                raise ValueError("Quantidade deve ser um número positivo")

        resultado = PedidoModel.create(usuario_id, itens)
        if "erro" in resultado:
            raise ValueError(resultado["erro"])

        return resultado

    @staticmethod
    def listar_usuario(usuario_id):
        return PedidoModel.find_by_user(usuario_id)

    @staticmethod
    def listar_todos():
        return PedidoModel.find_all()

    @staticmethod
    def atualizar_status(pedido_id, novo_status):
        status_validos = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]

        if novo_status not in status_validos:
            raise ValueError(f"Status inválido. Válidos: {', '.join(status_validos)}")

        PedidoModel.update_status(pedido_id, novo_status)
        return {"mensagem": "Status atualizado com sucesso"}
