# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

---

## Análise Manual de Problemas

### 🔴 CRITICAL/HIGH (2)
- **AP-02.1 | Hardcoded SECRET_KEY** — `app.py:13` expõe chave secreta no código-fonte sem externalização para variáveis de ambiente.
- **AP-02.2 | Hardcoded Email Credentials** — `services/notification_service.py:9-10` contém credenciais de produção (SMTP user/password) escritas no código.

### 🟡 MEDIUM (2)
- **AP-08.1 | Duplicação de Código** — Múltiplas rotas contêm padrões repetidos de validação e serialização sem abstração centralizada.
- **AP-11 | CORS Inadequado** — `app.py:15` configura CORS sem restrições ou configuração por ambiente, aceitando qualquer origem.

### 🟢 LOW (2)
- **AP-09.1 | Magic Numbers** — Valores literais como limites de paginação, timeouts e constantes de negócio espalhados sem documentação.
- **AP-10.1 | Nomenclatura Confusa** — Variáveis e funções com nomes genéricos ou abreviações obscuras dificultam compreensão do código.

Para análise detalhada, veja `reports/audit-report.md`.
