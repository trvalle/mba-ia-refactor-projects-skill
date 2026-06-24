---
name: refactor-arch
description: Audita e refatora qualquer projeto para o padrao MVC. Detecta anti-patterns (God Class, SQL Injection, hardcoded credentials, N+1 queries), gera relatorio de auditoria com severidade CRITICAL/HIGH/MEDIUM/LOW e reestrutura o codigo em 3 fases sequenciais.
---

# Skill: refactor-arch
# Auditoria e Refatoração Arquitetural → Padrão MVC

## Propósito
Esta skill analisa qualquer codebase, detecta problemas arquiteturais e de qualidade, gera um relatório de auditoria estruturado e refatora o projeto para o padrão MVC — de forma agnóstica de tecnologia.

## Arquivos de Referência
Antes de iniciar qualquer fase, carregue TODOS os arquivos de referência desta skill:
- `.claude/skills/refactor-arch/01-project-analysis.md` → heurísticas de análise
- `.claude/skills/refactor-arch/02-antipatterns-catalog.md` → catálogo de anti-patterns
- `.claude/skills/refactor-arch/03-audit-report-template.md` → template do relatório
- `.claude/skills/refactor-arch/04-mvc-guidelines.md` → padrão MVC alvo
- `.claude/skills/refactor-arch/05-refactoring-playbook.md` → playbook de transformações

## Execução Sequencial

### FASE 1 — ANÁLISE DO PROJETO

**Objetivo:** Mapear completamente o projeto antes de qualquer julgamento.

**Passos obrigatórios:**

1. Liste TODOS os arquivos do projeto recursivamente (ignore node_modules, __pycache__, .git, venv, dist, build)
2. Para cada arquivo de código-fonte, leia o conteúdo completo
3. Aplique as heurísticas do arquivo `01-project-analysis.md` para detectar:
   - Linguagem principal e versão (se detectável)
   - Framework e versão (se detectável)
   - Banco de dados e método de acesso
   - Domínio da aplicação (e-commerce, LMS, task manager, etc.)
   - Arquitetura atual (monolítica, em camadas parciais, etc.)
   - Número exato de arquivos analisados
   - Total aproximado de linhas de código
4. Imprima o resumo da análise no formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:       [linguagem + versão]
Framework:      [framework + versão]
Database:       [banco + método de acesso]
Dependencies:   [lista das principais]
Domain:         [descrição do domínio]
Architecture:   [descrição da arquitetura atual]
Source files:   [N files analyzed]
Lines of code:  ~[N] lines
DB tables:      [lista de tabelas detectadas, se aplicável]
================================
```

5. **NÃO modifique nenhum arquivo nesta fase.**

---

### FASE 2 — AUDITORIA DE ANTI-PATTERNS

**Objetivo:** Identificar todos os problemas com localização exata e severidade.

**Passos obrigatórios:**

1. Para cada arquivo de código-fonte, aplique TODOS os checks do catálogo `02-antipatterns-catalog.md`
2. Para cada problema encontrado, registre:
   - ID do anti-pattern (ex: AP-01)
   - Severidade: CRITICAL / HIGH / MEDIUM / LOW
   - Arquivo e número de linha(s) exatos
   - Descrição específica do problema (não genérica)
   - Impacto na manutenção, segurança ou performance
   - Recomendação de correção
3. Verifique especificamente APIs deprecated conforme a linguagem/framework detectado
4. Conte e agrupe os findings por severidade
5. Gere o relatório completo usando o template de `03-audit-report-template.md`
6. Ordene os findings: CRITICAL → HIGH → MEDIUM → LOW
7. Salve o relatório em `reports/audit-report.md` dentro do projeto atual

8. Imprima o resumo e **PAUSE OBRIGATORIAMENTE** com a seguinte mensagem:

```
================================
ARCHITECTURE AUDIT REPORT
================================
[relatório completo aqui]
================================
Total: [N] findings
CRITICAL: [N] | HIGH: [N] | MEDIUM: [N] | LOW: [N]
================================

⚠️  ATENÇÃO: A Fase 3 irá MODIFICAR arquivos do projeto.
    Revise o relatório acima antes de confirmar.

Proceed with refactoring (Phase 3)? [y/n]
```

9. **Aguarde a confirmação do usuário. NÃO prossiga para a Fase 3 sem confirmação explícita "y" ou "yes".**

---

### FASE 3 — REFATORAÇÃO PARA MVC

**Objetivo:** Reestruturar o projeto para o padrão MVC, eliminando todos os anti-patterns CRITICAL e HIGH.

**Pré-condição:** Só execute após confirmação explícita do usuário na Fase 2.

**Passos obrigatórios:**

1. **Backup:** Antes de modificar qualquer arquivo, liste exatamente o que será criado, movido e deletado. Confirme que o usuário entende.

2. **Crie a nova estrutura de diretórios** conforme `04-mvc-guidelines.md` para a linguagem detectada:
   - `src/config/` → configurações e variáveis de ambiente
   - `src/models/` → entidades e acesso a dados
   - `src/controllers/` → lógica de negócio e orquestração
   - `src/views/` ou `src/routes/` → roteamento e apresentação
   - `src/middlewares/` → autenticação, error handling, validação
   - Entry point principal (app.py ou app.js) como composition root

3. **Execute as transformações** usando o playbook `05-refactoring-playbook.md`:
   - Extraia credenciais hardcoded para `.env` + `.env.example`
   - Separe God Classes em módulos por domínio
   - Mova queries SQL/ORM para models
   - Mova lógica de negócio de routes para controllers
   - Centralize error handling em middleware
   - Elimine código duplicado com abstrações
   - Corrija N+1 queries
   - Adicione validação de entrada nas rotas

4. **Preserve comportamento externo:**
   - Todos os endpoints originais devem continuar existindo nos mesmos paths
   - Todos os métodos HTTP originais devem ser mantidos
   - Os schemas de request/response não devem mudar

5. **Validação automática:**

   Para Python/Flask:
   ```bash
   # Instalar dependências
   pip install -r requirements.txt
   
   # Verificar boot
   python -c "from app import app; print('✓ App importado com sucesso')"
   
   # Iniciar servidor em background e testar endpoints
   python app.py &
   sleep 2
   # Testar cada endpoint original com curl
   ```

   Para Node.js/Express:
   ```bash
   # Instalar dependências
   npm install
   
   # Verificar boot
   node -e "require('./src/app'); console.log('✓ App importado com sucesso')"
   
   # Iniciar servidor em background e testar endpoints
   node src/app.js &
   sleep 2
   # Testar cada endpoint original com curl
   ```

6. **Imprima o relatório final:**

```
================================
PHASE 3: REFACTORING COMPLETE
================================
New Project Structure:
[árvore de diretórios da nova estrutura]

Changes Summary:
  Files created:   [N]
  Files modified:  [N]
  Files removed:   [N]
  Endpoints preserved: [N/N]

Anti-patterns resolved:
  ✓ [lista dos anti-patterns corrigidos]

Validation:
  ✓ Application boots without errors
  ✓ All [N] endpoints respond correctly
  ✓ Zero CRITICAL anti-patterns remaining
  ✓ Zero HIGH anti-patterns remaining
================================
```

7. **Salve o relatório final** appended em `reports/audit-report.md`

---

## Regras Invioláveis

1. **NUNCA modifique arquivos na Fase 1 ou Fase 2**
2. **SEMPRE pause e aguarde confirmação antes da Fase 3**
3. **NUNCA altere paths/métodos de endpoints existentes**
4. **SEMPRE crie `.env.example` ao extrair credenciais hardcoded**
5. **SEMPRE valide o boot da aplicação após refatoração**
6. **Se a validação falhar, reverta as mudanças e reporte o erro**
7. **Seja agnóstico de tecnologia — leia o contexto, não assuma**
