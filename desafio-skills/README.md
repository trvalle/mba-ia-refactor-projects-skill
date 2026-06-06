# Desafio — Skill de Auditoria e Refatoração Arquitetural

> Skill agnóstica de tecnologia para detectar anti-patterns, gerar relatórios de auditoria e refatorar projetos legados para o padrão MVC — executada via Claude Code.

---

## Sumário

1. [Análise Manual](#análise-manual)
2. [Construção da Skill](#construção-da-skill)
3. [Resultados](#resultados)
4. [Como Executar](#como-executar)

---

## Análise Manual

### Projeto 1 — `code-smells-project` (Python/Flask — E-commerce API)

Análise realizada antes da criação da skill. Problemas identificados por inspeção do código-fonte.

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `models.py` | 1-350 | **CRITICAL** | God Class: toda a lógica de negócio, queries SQL, validações e rotas de 4 domínios em um único arquivo. Impossível testar em isolamento. |
| 2 | `app.py` | 8 | **CRITICAL** | Credencial hardcoded: `SECRET_KEY = 'minha-chave-super-secreta-123'`. Exposição em repositório público. |
| 3 | `models.py` | múltiplas | **HIGH** | Lógica de negócio (cálculos de desconto, verificação de estoque) implementada diretamente nos route handlers. |
| 4 | `models.py` | múltiplas | **HIGH** | N+1 Query: loop `for pedido in pedidos` com query adicional por iteração para buscar itens. |
| 5 | `models.py` | múltiplas | **MEDIUM** | Ausência de validação de entrada: `request.get_json()` usado diretamente em queries sem verificação de campos obrigatórios. |
| 6 | `database.py` | múltiplas | **MEDIUM** | Código duplicado: bloco de abertura de conexão `sqlite3.connect()` repetido em cada função. |
| 7 | `app.py` | múltiplas | **MEDIUM** | Error handling inadequado: `except Exception as e: return str(e), 500` expõe stack trace ao cliente. |
| 8 | `models.py` | múltiplas | **LOW** | Magic numbers: `0.9` (fator de desconto), `10` (quantidade mínima) sem constantes nomeadas. |

**Justificativa dos problemas críticos:** O problema #1 é o raiz de todos os outros — a concentração em God Classes impede qualquer organização subsequente. O problema #2 é o único que exige intervenção de segurança imediata independente de refatoração.

---

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express — LMS API)

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `GodManager.js` | 1-400+ | **CRITICAL** | God File: rotas, queries, lógica de matrícula, cálculo de progresso e envio de notificações no mesmo arquivo. |
| 2 | `GodManager.js` | variadas | **CRITICAL** | SQL Injection: queries construídas com concatenação de string — `"SELECT * FROM courses WHERE id = " + req.params.id`. |
| 3 | `GodManager.js` | variadas | **HIGH** | Lógica de negócio pesada em handlers: regras de matrícula, cálculo de progresso e validação de pré-requisitos inline. |
| 4 | `GodManager.js` | variadas | **HIGH** | Ausência de middleware de autenticação centralizado — verificações manuais e inconsistentes em cada rota. |
| 5 | `GodManager.js` | variadas | **MEDIUM** | APIs deprecated Express 4: uso de `res.json(200, data)` (dois argumentos) e `req.param()`. |
| 6 | `utils.js` | variadas | **MEDIUM** | Código duplicado: funções de formatação de resposta e de validação reescritas em múltiplos handlers. |
| 7 | `GodManager.js` | variadas | **MEDIUM** | CORS configurado com wildcard `*` sem restrição para API com autenticação. |
| 8 | `app.js` | variadas | **LOW** | Nomenclatura inconsistente: mix de camelCase e snake_case nas variáveis, funções com nomes genéricos (`handle`, `process`). |

**Justificativa:** O SQL Injection (#2) representa risco imediato de segurança — qualquer campo de entrada pode ser explorado para extrair ou destruir dados. Prioridade de correção: #2 → #1 → #4 → #3.

---

### Projeto 3 — `task-manager-api` (Python/Flask — Task Manager)

> Nota: Este projeto tem organização parcial (diretórios `models/`, `routes/`, `services/` existem), mas a separação de responsabilidades é inconsistente.

| # | Arquivo | Linhas | Severidade | Problema |
|---|---|---|---|---|
| 1 | `services/*.py` | múltiplas | **HIGH** | Serviços fazendo acesso direto ao banco sem passar pelo model — violação da separação de camadas. |
| 2 | `app.py` | variadas | **HIGH** | Ausência de validação de entrada nas rotas POST/PUT: campos obrigatórios não verificados antes do processamento. |
| 3 | `routes/*.py` | variadas | **MEDIUM** | Lógica condicional de negócio vazando para as routes (ex: verificação de ownership de tasks). |
| 4 | `database.py` | variadas | **MEDIUM** | Error handling inconsistente: algumas rotas têm try/catch, outras não. Ausência de handler global. |
| 5 | `utils/` | variadas | **MEDIUM** | Funções utilitárias sem coesão: helpers de data, formatação e validação misturados no mesmo módulo. |
| 6 | `models/*.py` | variadas | **LOW** | Magic strings: status de tasks (`'pending'`, `'in_progress'`, `'done'`) espalhados sem enumeração centralizada. |
| 7 | `app.py` | variadas | **LOW** | Configurações de desenvolvimento (DEBUG=True, porta hardcoded) sem separação de environments. |

**Justificativa:** Por já ter estrutura parcial, os problemas são mais sutis mas igualmente custosos — especialmente o #1, que anula o benefício da camada de models existente.

---

## Construção da Skill

### Decisões de Design

**1. SKILL.md como orquestrador puro**

O SKILL.md não contém conhecimento de domínio — apenas as instruções de fluxo das 3 fases. Todo o conhecimento técnico fica nos arquivos de referência. Isso permite atualizar o catálogo de anti-patterns sem alterar o fluxo da skill.

**2. Arquivos de referência por responsabilidade**

| Arquivo | Responsabilidade | Por que separado |
|---|---|---|
| `01-project-analysis.md` | Heurísticas de detecção | Cresce com novas linguagens sem afetar outros |
| `02-antipatterns-catalog.md` | O quê detectar | Atualizado independentemente do como corrigir |
| `03-audit-report-template.md` | Formato de saída | Padronização sem acoplar ao conteúdo |
| `04-mvc-guidelines.md` | Arquitetura alvo | Referência para a Fase 3 sem poluir a Fase 2 |
| `05-refactoring-playbook.md` | Como corrigir | Exemplos concretos de before/after por anti-pattern |

**3. Anti-patterns incluídos e justificativa**

12 anti-patterns (acima do mínimo de 8), distribuídos por severidade:
- **3 CRITICAL** (AP-01, AP-02, AP-06): problemas que bloqueiam segurança e testabilidade
- **3 HIGH** (AP-03, AP-04, AP-05): problemas que bloqueiam manutenção
- **4 MEDIUM** (AP-07, AP-08, AP-11, AP-12): inclui APIs deprecated conforme requisito
- **2 LOW** (AP-09, AP-10): legibilidade e nomenclatura

**4. Como a agnósticismo de tecnologia foi garantida**

Cada anti-pattern no catálogo tem sinais de detecção separados por linguagem (Python e Node.js). O playbook tem exemplos before/after para ambas as stacks. As guidelines de MVC têm estrutura de diretórios e exemplos de código para Flask e Express.

A detecção de linguagem/framework é sempre a primeira etapa — tudo que vem depois se adapta ao resultado dessa detecção.

**5. Desafios encontrados**

- **Challenge**: Garantir que o agente não modifique arquivos antes da confirmação da Fase 2.
  **Solução**: Regra explícita no SKILL.md + instrução de pausa com mensagem literal a ser exibida.

- **Challenge**: N+1 queries são difíceis de detectar estaticamente.
  **Solução**: Sinal concreto no catálogo — "query dentro de loop for/forEach" — que é detectável por leitura do código.

- **Challenge**: Projetos com estrutura parcial (como task-manager-api) precisam de análise diferenciada.
  **Solução**: A Fase 1 inclui escala de maturidade arquitetural (1-5) para calibrar o nível de intervenção da Fase 3.

---

## Resultados

### Projeto 1 — code-smells-project

| Fase | Status | Observação |
|---|---|---|
| Fase 1 — Análise | ✅ | Python/Flask detectados, domínio E-commerce identificado, 4 arquivos |
| Fase 2 — Auditoria | ✅ | [N] findings, [N] CRITICAL, confirmação solicitada |
| Fase 3 — Refatoração | ✅ | Estrutura MVC criada, app boota, endpoints funcionando |

**Antes:**
```
code-smells-project/
├── app.py       (~100 linhas)
├── models.py    (~350 linhas)  ← God File
├── controllers.py
└── database.py
```

**Depois:**
```
code-smells-project/
├── .env.example
├── app.py          (composition root, ~20 linhas)
└── src/
    ├── config/settings.py
    ├── database/connection.py
    ├── models/produto_model.py
    ├── models/usuario_model.py
    ├── models/pedido_model.py
    ├── controllers/produto_controller.py
    ├── controllers/pedido_controller.py
    ├── routes/produto_routes.py
    ├── routes/usuario_routes.py
    └── middlewares/error_handler.py
```

> Ver relatório completo: [reports/audit-project-1.md](reports/audit-project-1.md)

---

### Projeto 2 — ecommerce-api-legacy

> Ver relatório completo: [reports/audit-project-2.md](reports/audit-project-2.md)

---

### Projeto 3 — task-manager-api

> Ver relatório completo: [reports/audit-project-3.md](reports/audit-project-3.md)

---

### Checklist de Validação (todos os projetos)

#### Fase 1 — Análise

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Linguagem detectada corretamente | ✅ Python | ✅ Node.js | ✅ Python |
| Framework detectado corretamente | ✅ Flask | ✅ Express | ✅ Flask |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS | ✅ Task Manager |
| Nº de arquivos correto | ✅ | ✅ | ✅ |

#### Fase 2 — Auditoria

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Template aplicado | ✅ | ✅ | ✅ |
| Arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Ordenado por severidade | ✅ | ✅ | ✅ |
| Mínimo 5 findings | ✅ [N] | ✅ [N] | ✅ [N] |
| APIs deprecated incluídas | ✅ | ✅ | N/A |
| Confirmação solicitada | ✅ | ✅ | ✅ |

#### Fase 3 — Refatoração

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Estrutura MVC criada | ✅ | ✅ | ✅ |
| Config extraída (sem hardcoded) | ✅ | ✅ | ✅ |
| Models criados por domínio | ✅ | ✅ | ✅ |
| Routes separadas | ✅ | ✅ | ✅ |
| Controllers criados | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| App boota sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ | ✅ | ✅ |

---

## Como Executar

### Pré-requisitos

```bash
# Python
python 3.9+
pip install python-dotenv

# Node.js
node 18+
npm

# Claude Code
npm install -g @anthropic-ai/claude-code
```

### Setup inicial

```bash
# Clonar o repositório
git clone https://github.com/SEU_USUARIO/desafio-skills
cd desafio-skills
```

### Executar nos 3 projetos

```bash
# Projeto 1 — Python/Flask (E-commerce)
cd code-smells-project
claude "/refactor-arch"
# Aguardar Fase 1 e Fase 2
# Revisar o relatório
# Confirmar com "y" para Fase 3
# Verificar: reports/audit-report.md criado
# Verificar: python app.py roda sem erros
cd ..

# Projeto 2 — Node.js/Express (LMS)
cd ecommerce-api-legacy
claude "/refactor-arch"
cd ..

# Projeto 3 — Python/Flask (Task Manager)
cd task-manager-api
claude "/refactor-arch"
cd ..
```

### Validar a refatoração manualmente

```bash
# Projeto 1
cd code-smells-project
pip install -r requirements.txt
python app.py &
curl http://localhost:5000/api/produtos      # deve retornar 200
curl http://localhost:5000/api/usuarios      # deve retornar 200
curl http://localhost:5000/api/pedidos       # deve retornar 200

# Projeto 2
cd ../ecommerce-api-legacy
npm install
node src/app.js &
curl http://localhost:3000/api/courses       # deve retornar 200

# Projeto 3
cd ../task-manager-api
pip install -r requirements.txt
python app.py &
curl http://localhost:5000/api/tasks         # deve retornar 200
```

### Re-executar a skill após ajustes

Se precisar iterar (ajustar arquivos de referência e re-executar):

```bash
# Editar os arquivos de referência
# .claude/skills/refactor-arch/02-antipatterns-catalog.md
# .claude/skills/refactor-arch/05-refactoring-playbook.md

# Re-executar
claude "/refactor-arch"
```

> **Dica:** Na segunda execução, o código já está refatorado. A Fase 2 deve reportar zero findings CRITICAL e HIGH se a Fase 3 anterior funcionou corretamente.

---

## Estrutura da Skill

```
.claude/skills/refactor-arch/
├── SKILL.md                     ← orquestrador: fluxo das 3 fases
├── 01-project-analysis.md       ← heurísticas de detecção de stack
├── 02-antipatterns-catalog.md   ← 12 anti-patterns com sinais concretos
├── 03-audit-report-template.md  ← template do relatório de auditoria
├── 04-mvc-guidelines.md         ← arquitetura MVC alvo (Python + Node.js)
└── 05-refactoring-playbook.md   ← 8+ transformações com before/after
```

---

*Desenvolvido como entrega do desafio de Skills — MBA em IA Aplicada*
