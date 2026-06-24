# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

---

## Análise Manual de Problemas

### 🔴 CRITICAL/HIGH (2)
- **AP-02 | Hardcoded Credentials / Secrets** — Credenciais de produção (senha DB, chave API pagamento, SMTP) escritas no código; seed com senha padrão hardcoded.
- **AP-01 | God Class / God File** — Classe `AppManager` concentra 142 linhas com inicialização de banco, rotas, validação, processamento de pagamento, tudo inline sem separação de camadas.

### 🟡 MEDIUM (2)
- **AP-08 | Código Duplicado (DRY Violation)** — Padrão callback hell repetido em múltiplos handlers; error handling `if (err) return res.status(500)...` copiado 6+ vezes sem abstração.
- **AP-09 | Magic Numbers e Magic Strings** — `cc.startsWith("4")` sem documentação (Visa), senha padrão `'123'`, `10000` iterações de hash, `substring(0, 2)` e `substring(0, 10)` sem explicação.

### 🟢 LOW (2)
- **AP-06 | Ausência de Validação de Tipo** — Além de presença, não há validação de tipo; `cid` (course_id) e `cc` (credit card) podem ser qualquer coisa sem conversão prévia.
- **AP-11 | CORS Não Configurado** — Sem middleware CORS explícito; frontend em outro domínio receberá erro de CORS bloqueando cross-origin requests.

Para análise detalhada, veja `reports/audit-report.md`.
