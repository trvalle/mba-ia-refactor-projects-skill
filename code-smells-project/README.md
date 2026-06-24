# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

---

## Análise Manual de Problemas

### 🔴 CRITICAL/HIGH (1)
- **AP-06 | SQL Injection Vulnerability** — Todas as queries usam concatenação de strings em vez de prepared statements, permitindo injeção SQL via parâmetros não validados. Impacto crítico: extrair/modificar/deletar dados ou bypass de autenticação.

### 🟡 MEDIUM (2)
- **AP-08 | Código Duplicado (DRY Violation)** — Funções `get_pedidos_usuario()` e `get_todos_pedidos()` são 95% idênticas; `criar_produto()` e `atualizar_produto()` duplicam validação de campos.
- **AP-11 | CORS Inadequado** — CORS configurado com wildcard implícito `CORS(app)`, aceitando QUALQUER origem para API sensível de e-commerce.

### 🟢 LOW (2)
- **AP-10 | Nomenclatura Confusa** — Mix de convenções: `get_todos_*` vs `listar_*`, `criar_*` vs `create_*`, inconsistência em padrões de naming.
- **AP-09 | Magic Numbers e Magic Strings** — Valores literais sem nomes (10000, 5000, 1000, 0.1, 0.05, 0.02) e status hardcoded ('pendente', 'aprovado', 'cancelado') dificultam manutenção.

Para análise detalhada, veja `reports/audit-report.md`.
