from src.database import get_db

class RelatorioModel:
    DESCONTO_MINIMO_FATURAMENTO = 1000
    DESCONTO_MEDIO_FATURAMENTO = 5000
    DESCONTO_MAXIMO_FATURAMENTO = 10000
    FATOR_DESCONTO_MINIMO = 0.02
    FATOR_DESCONTO_MEDIO = 0.05
    FATOR_DESCONTO_MAXIMO = 0.1

    @staticmethod
    def gerar_vendas():
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) as total FROM pedidos")
        total_pedidos = cursor.fetchone()["total"]

        cursor.execute("SELECT SUM(total) as faturamento FROM pedidos")
        faturamento = cursor.fetchone()["faturamento"] or 0

        cursor.execute("SELECT COUNT(*) as total FROM pedidos WHERE status = ?", ("pendente",))
        pendentes = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as total FROM pedidos WHERE status = ?", ("aprovado",))
        aprovados = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as total FROM pedidos WHERE status = ?", ("cancelado",))
        cancelados = cursor.fetchone()["total"]

        desconto = 0
        if faturamento > RelatorioModel.DESCONTO_MAXIMO_FATURAMENTO:
            desconto = faturamento * RelatorioModel.FATOR_DESCONTO_MAXIMO
        elif faturamento > RelatorioModel.DESCONTO_MEDIO_FATURAMENTO:
            desconto = faturamento * RelatorioModel.FATOR_DESCONTO_MEDIO
        elif faturamento > RelatorioModel.DESCONTO_MINIMO_FATURAMENTO:
            desconto = faturamento * RelatorioModel.FATOR_DESCONTO_MINIMO

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0
        }
