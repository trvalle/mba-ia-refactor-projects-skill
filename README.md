# Desafio — Skill de Auditoria e Refatoração Arquitetural

> Skill agnóstica de tecnologia para detectar anti-patterns, gerar relatórios de auditoria e refatorar projetos legados para o padrão MVC — executada via Claude Code.

**Repositório:** https://github.com/trvalle/mba-ia-refactor-projects-skill

---

## Sumário

1. [Análise Manual](#análise-manual)
2. [Construção da Skill](#construção-da-skill)
3. [Resultados](#resultados)
4. [Como Executar](#como-executar)

---

## Análise Manual

### Projeto 1 — `code-smells-project` (Python/Flask 3.1.1 — E-commerce API)

Análise realizada por inspeção manual antes da criação da skill. 4 arquivos, ~784 linhas.

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `models.py` | 1–315 | **CRITICAL** | God Class: toda a lógica de negócio, queries SQL, validações e rotas de 4 domínios (produtos, usuários, pedidos, itens) em um único arquivo. Impossível testar em isolamento. |
| 2 | `app.py` | 7 | **CRITICAL** | Hardcoded credential: `SECRET_KEY = 'minha-chave-super-secreta-123'`. Exposta em repositório público. |
| 3 | `models.py` | múltiplas | **CRITICAL** | SQL Injection: 21 ocorrências de concatenação direta de strings em queries — `"SELECT * FROM produtos WHERE id = " + str(id)`. |
| 4 | `models.py` | 171–233 | **HIGH** | N+1 Query: loop `for pedido in pedidos` com query adicional por iteração para buscar itens e produtos. 10 pedidos = 21 queries. |
| 5 | `controllers.py` | 289 | **HIGH** | Endpoint `/health` expõe `secret_key` no response JSON — vazamento ativo de credencial. |
| 6 | `app.py` | 69 | **HIGH** | Endpoint `/admin/query` executa SQL arbitrário sem qualquer validação — Remote Code Execution via SQL. |
| 7 | `models.py` | múltiplas | **MEDIUM** | Ausência de validação de entrada: `request.get_json()` usado diretamente em queries sem verificação de campos obrigatórios. |
| 8 | `models.py` | múltiplas | **MEDIUM** | Código duplicado: bloco `sqlite3.connect()` repetido em cada função. |
| 9 | `models.py` / `controllers.py` | 256–262, 52 | **LOW** | Magic numbers e magic strings: faixas de faturamento `10000`/`5000`/`1000` e descontos `0.1`/`0.05`/`0.02` no relatório de vendas; status `'pendente'`/`'aprovado'`/`'cancelado'` e lista de categorias válidas como literais, sem constantes nomeadas. |
| 10 | `models.py` / `controllers.py` | múltiplas | **LOW** | Nomenclatura inconsistente: mistura de convenções `get_todos_*` vs `listar_*` e `criar_*` vs `create_*`, reduzindo a previsibilidade da API interna. |

**Justificativa:** O SQL Injection (#3) é o risco mais imediato — qualquer campo de entrada pode ser explorado para extrair ou destruir dados em produção. O endpoint `/admin/query` (#6) representa execução arbitrária de SQL, classificado separadamente por representar um vetor de ataque diferente do SQL Injection por concatenação.

---

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express 4.18.2 — LMS API)

3 arquivos, ~182 linhas. Estrutura completamente plana — monolito em um único God File.

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `AppManager.js` | 1–142 | **CRITICAL** | God Class: rotas, queries SQL, lógica de checkout, cálculo de pagamento, gestão de matrícula e logs de auditoria no mesmo arquivo e classe. |
| 2 | `AppManager.js` | múltiplas | **CRITICAL** | Hardcoded credentials: `dbPass`, `paymentGatewayKey` e credenciais SMTP escritas diretamente no código. |
| 3 | `AppManager.js` | múltiplas | **HIGH** | Lógica de negócio pesada em handlers: validação de cartão, cálculo de pagamento e lógica de matrícula inline no route handler. |
| 4 | `AppManager.js` | múltiplas | **HIGH** | N+1 Query crítico: endpoint `/api/admin/financial-report` executa ~2000 queries para uma base com 1000 usuários. |
| 5 | `AppManager.js` | múltiplas | **HIGH** | Ausência de middleware de autenticação centralizado — verificações manuais inconsistentes em cada rota. |
| 6 | `AppManager.js` | múltiplas | **MEDIUM** | APIs deprecated Express 4: `res.json(200, data)` (dois argumentos) e `req.param()` em uso. |
| 7 | `utils.js` | múltiplas | **MEDIUM** | Código duplicado: funções de formatação de resposta e validação reescritas em múltiplos handlers. |
| 8 | `app.js` | múltiplas | **MEDIUM** | CORS configurado com wildcard `*` sem restrição para API com autenticação. |
| 9 | `AppManager.js` / `utils.js` | 18, 46, 19–22 | **LOW** | Magic numbers e magic strings: `cc.startsWith("4")` (prefixo Visa não documentado), senha padrão `'123'` no seed, `10000` iterações de hash e `substring(0, 2)`/`substring(0, 10)` sem explicação. |
| 10 | `AppManager.js` / `utils.js` | 28–34 | **LOW** | Nomenclatura confusa: variáveis de uma letra (`u`, `e`, `cid`, `cc`, `enr`) e função `badCrypto()` com nome não descritivo, aumentando a curva de leitura do código. |

**Justificativa:** O N+1 (#4) de ~2000 queries é o achado de performance mais crítico do conjunto dos 3 projetos. Em produção com volume real, este endpoint causaria timeout e indisponibilidade. Prioridade de correção: #2 (segurança imediata) → #4 (estabilidade) → #1 (arquitetura).

---

### Projeto 3 — `task-manager-api` (Python/Flask 3.0.0 + SQLAlchemy — Task Manager)

10 arquivos, ~882 linhas. Único projeto com estrutura parcialmente organizada (models/, routes/, services/ existentes).

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `app.py` | 13 | **CRITICAL** | Hardcoded `SECRET_KEY = 'super-secret-key-123'`. |
| 2 | `services/notification_service.py` | 9–10 | **CRITICAL** | Credenciais SMTP hardcoded: `email_password='senha123'`. Vetor de comprometimento de conta de email. |
| 3 | `routes/task_routes.py` | 85–154 | **HIGH** | Handler `create_task` com 70+ linhas misturando validação, queries e lógica de negócio — viola Single Responsibility. |
| 4 | `routes/task_routes.py` | 11–63 | **HIGH** | N+1 Query: 1 query para tasks + N queries para usuário + N queries para categoria. 100 tasks = 201 queries. |
| 5 | `routes/report_routes.py` | 53–68 | **HIGH** | N+1 Query em relatório: 1 + N + M queries onde N = usuários e M = tasks por usuário. |
| 6 | `routes/task_routes.py` | múltiplas | **HIGH** | `bare except:` em 5+ handlers — captura `KeyboardInterrupt`, `SystemExit` e silencia todos os bugs. |
| 7 | `routes/task_routes.py` | 30–39, 71–80 | **MEDIUM** | Lógica de `is_overdue` duplicada 3+ vezes — método `Task.is_overdue()` existe no model mas não é usado. |
| 8 | `routes/task_routes.py` | múltiplas | **MEDIUM** | Transformação manual `task → dict` duplicada em vez de usar `task.to_dict()` já disponível. |
| 9 | `utils/helpers.py` / rotas | múltiplas | **LOW** | Magic numbers e magic strings: limites de paginação, prioridades e status literais espalhados pelas rotas em vez de constantes nomeadas centralizadas. |
| 10 | `routes/` / `models/` | múltiplas | **LOW** | Nomenclatura genérica: variáveis abreviadas e nomes pouco descritivos em handlers dificultam a compreensão do fluxo sem contexto adicional. |

**Justificativa:** Por já ter estrutura parcial, os problemas são mais sutis. O `bare except` (#6) é particularmente problemático porque silencia todos os erros em produção — debugar se torna inviável. Os N+1 (#4 e #5) são agravados pelo ORM: cada acesso `user.tasks` sem eager loading dispara uma query adicional.

---

## Construção da Skill

### Decisões de Design

**1. SKILL.md como orquestrador puro, conhecimento nos arquivos de referência**

O SKILL.md contém apenas o fluxo das 3 fases e regras invioláveis. Todo o conhecimento técnico fica nos 5 arquivos de referência. Isso permite atualizar o catálogo de anti-patterns sem alterar o fluxo, e vice-versa.

**2. Estrutura de arquivos por responsabilidade única**

| Arquivo | Responsabilidade | Tamanho |
|---|---|---|
| `SKILL.md` | Fluxo das 3 fases + regras | ~150 linhas |
| `01-project-analysis.md` | Heurísticas de detecção de stack | ~120 linhas |
| `02-antipatterns-catalog.md` | 12 anti-patterns com sinais concretos | ~300 linhas |
| `03-audit-report-template.md` | Template padronizado do relatório | ~80 linhas |
| `04-mvc-guidelines.md` | Arquitetura MVC alvo com exemplos | ~250 linhas |
| `05-refactoring-playbook.md` | 8 transformações com before/after | ~400 linhas |

**3. Anti-patterns incluídos: 12 (acima do mínimo de 8)**

Distribuição: 3 CRITICAL / 3 HIGH / 4 MEDIUM / 2 LOW

Os 3 CRITICAL (God Class, Hardcoded Credentials, SQL Injection) foram priorizados por representarem bloqueadores de segurança e testabilidade — não apenas problemas de qualidade. Os 4 MEDIUM incluem APIs deprecated (requisito explícito do desafio) com tabelas separadas por framework (Flask e Express) com versão exata de deprecação.

**4. Agnósticismo de tecnologia — como foi garantido**

Cada anti-pattern no catálogo tem **sinais de detecção separados por linguagem** com exemplos de código reais. O playbook tem exemplos before/after para Python/Flask E Node.js/Express. A detecção de linguagem/framework é sempre o primeiro passo — tudo que vem depois se adapta ao resultado dessa detecção. Validado nos 3 projetos: Python (×2) e Node.js (×1).

**5. Frontmatter YAML obrigatório (descoberto na execução)**

A partir do Claude Code v2.1.101, skills precisam de frontmatter YAML com `name` e `description` para serem registradas como slash commands. Sem isso, o comando `/refactor-arch` não é reconhecido. O `description` serve também como trigger de invocação autônoma pelo agente.

**6. Desafios encontrados**

| Desafio | Solução |
|---|---|
| Claude Code v2.1 não reconhecia `/refactor-arch` | Adicionado frontmatter YAML com `name: refactor-arch` e `description` ao SKILL.md |
| Script `setup-skill.sh` falhava porque projetos estavam um nível acima | Identificado que os projetos estão em `/mba-ia-refactor-projects-skill-main/`, não dentro de `desafio-skills/` |
| N+1 queries difíceis de detectar estaticamente | Sinal concreto no catálogo: "query dentro de loop for/forEach" — detectável por leitura do código |
| Projetos com estrutura parcial (task-manager-api) precisam de análise diferenciada | Escala de maturidade 1–5 na Fase 1 calibra o nível de intervenção da Fase 3 |

---

## Resultados

### Consolidado dos 3 Projetos

| Projeto | Stack | Findings | CRITICAL | HIGH | Endpoints | Maturidade |
|---|---|---|---|---|---|---|
| code-smells-project | Python/Flask 3.1.1 | **11** | 3 | 5 | 13/13 ✅ | 2/5 → 4/5 |
| ecommerce-api-legacy | Node.js/Express 4.18.2 | **12** | 2 | 3 | 3/3 ✅ | 1/5 → 4/5 |
| task-manager-api | Python/Flask 3.0.0 | **13** | 2 | 5 | 26/26 ✅ | 2.5/5 → 4/5 |
| **Total** | | **36** | **7** | **13** | **42/42** | |

### Achados de Destaque

- **21 ocorrências de SQL Injection** em code-smells-project → eliminadas com prepared statements
- **~2000 queries** por request no financial-report do ecommerce-api-legacy → 1 JOIN
- **Endpoint `/admin/query`** executava SQL arbitrário sem autenticação — Remote Code Execution via SQL
- **`bare except:`** em 5+ handlers do task-manager-api silenciava todos os erros em produção

### Antes e Depois — code-smells-project

```
ANTES                           DEPOIS
─────────────────────           ──────────────────────────────────
code-smells-project/            code-smells-project/
├── app.py        (~100L)       ├── .env.example
├── models.py     (~315L) ←God  ├── app.py              (~20L) composition root
├── controllers.py              └── src/
└── database.py                     ├── config/settings.py
                                    ├── database/connection.py
4 arquivos, 784 linhas              ├── models/produto_model.py
Maturidade: 2/5                     ├── models/usuario_model.py
SQL Injection: 21 ocorrências       ├── models/pedido_model.py
Credenciais: expostas               ├── models/relatorio_model.py
                                    ├── controllers/produto_controller.py
                                    ├── controllers/usuario_controller.py
                                    ├── controllers/pedido_controller.py
                                    ├── routes/produto_routes.py
                                    ├── routes/usuario_routes.py
                                    ├── routes/pedido_routes.py
                                    └── middlewares/error_handler.py

                                18 arquivos
                                Maturidade: 4/5
                                SQL Injection: 0
                                Credenciais: em .env
```

### Checklist de Validação

#### Fase 1 — Análise

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Linguagem detectada corretamente | ✅ Python | ✅ Node.js | ✅ Python |
| Framework detectado corretamente | ✅ Flask 3.1.1 | ✅ Express 4.18.2 | ✅ Flask 3.0.0 |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS | ✅ Task Manager |
| Nº de arquivos correto | ✅ 4 arquivos | ✅ 3 arquivos | ✅ 10 arquivos |

#### Fase 2 — Auditoria

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Template aplicado | ✅ | ✅ | ✅ |
| Arquivo e linhas exatos em cada finding | ✅ | ✅ | ✅ |
| Findings ordenados por severidade | ✅ | ✅ | ✅ |
| Mínimo 5 findings identificados | ✅ 11 | ✅ 12 | ✅ 13 |
| Pelo menos 1 CRITICAL ou HIGH | ✅ 3C+5H | ✅ 2C+3H | ✅ 2C+5H |
| APIs deprecated verificadas | ✅ (encontradas) | ✅ (encontradas) | ✅ (nenhuma) |
| Skill pausou e pediu confirmação | ✅ | ✅ | ✅ |

#### Fase 3 — Refatoração

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Estrutura MVC criada | ✅ | ✅ | ✅ |
| Config extraída (zero hardcoded) | ✅ | ✅ | ✅ |
| .env.example commitado | ✅ | ✅ | ✅ |
| Models criados por domínio | ✅ 4 models | ✅ 5 models | ✅ 3 models |
| Controllers criados | ✅ 3 controllers | ✅ 3 controllers | ✅ 3 controllers |
| Routes limpas (só roteamento) | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| App boota sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ 13/13 | ✅ 3/3 | ✅ 26/26 |
| Zero CRITICAL remanescentes | ✅ | ✅ | ✅ |
| Zero HIGH remanescentes | ✅ | ✅ | ✅ |

---

## Como Executar

### Pré-requisitos

```bash
# Python
python 3.9+
pip install python-dotenv flask flask-cors

# Node.js
node 18+
npm

# Claude Code
npm install -g @anthropic-ai/claude-code
claude --version  # deve retornar 2.1.x ou superior
```

### Clonar o repositório

```bash
git clone https://github.com/trvalle/mba-ia-refactor-projects-skill.git
cd mba-ia-refactor-projects-skill
```

### Instalar a skill nos projetos

A skill já está instalada em todos os projetos no repositório clonado. Para instalar em um novo projeto:

```bash
mkdir -p SEU_PROJETO/.claude/skills/refactor-arch
cp code-smells-project/.claude/skills/refactor-arch/* \
   SEU_PROJETO/.claude/skills/refactor-arch/
```

### Executar a skill

```bash
# Projeto 1
cd code-smells-project
claude
# > /refactor-arch

# Projeto 2
cd ../ecommerce-api-legacy
claude
# > /refactor-arch

# Projeto 3
cd ../task-manager-api
claude
# > /refactor-arch
```

**Fluxo de execução:**
1. Fase 1 imprime o resumo de análise automaticamente
2. Fase 2 gera o relatório e **pausa** — revisar antes de confirmar
3. Digitar `y` para iniciar a Fase 3
4. Fase 3 refatora e valida o boot + endpoints

### Validar a refatoração manualmente

```bash
# Projeto 1 — Python/Flask
cd code-smells-project
pip install -r requirements.txt
python app.py &
curl http://localhost:5000/api/produtos    # 200 OK
curl http://localhost:5000/api/usuarios   # 200 OK
curl http://localhost:5000/api/pedidos    # 200 OK

# Projeto 2 — Node.js/Express
cd ../ecommerce-api-legacy
npm install
node src/app.js &
curl http://localhost:3000/api/checkout          # endpoint disponível
curl http://localhost:3000/api/admin/financial-report  # 1 query (era ~2000)

# Projeto 3 — Python/Flask + SQLAlchemy
cd ../task-manager-api
pip install -r requirements.txt
python app.py &
curl http://localhost:5000/tasks     # 200 OK
curl http://localhost:5000/users     # 200 OK
curl http://localhost:5000/health    # 200 OK (sem credenciais expostas)
```

### Usar em projetos próprios

A skill é agnóstica de tecnologia. Para auditar qualquer projeto Python/Flask ou Node.js/Express:

```bash
cd SEU_PROJETO
# (copiar .claude/skills/refactor-arch/ conforme instrução acima)
claude
# > /refactor-arch
```

---

## Estrutura da Skill

```
.claude/skills/refactor-arch/
├── SKILL.md                     ← orquestrador: fluxo das 3 fases + regras invioláveis
├── 01-project-analysis.md       ← heurísticas de detecção de linguagem, framework, banco
├── 02-antipatterns-catalog.md   ← 12 anti-patterns com sinais concretos por linguagem
├── 03-audit-report-template.md  ← template padronizado do relatório de auditoria
├── 04-mvc-guidelines.md         ← arquitetura MVC alvo com exemplos Python + Node.js
└── 05-refactoring-playbook.md   ← 8 transformações com before/after por linguagem
```

---

*Desenvolvido como entrega do desafio de Skills — MBA em IA Aplicada*
*Skill executada via Claude Code v2.1.167 | Haiku 4.5*
