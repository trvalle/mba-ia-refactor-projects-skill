# 03 — Template do Relatório de Auditoria

## Instruções de Uso
Use este template para gerar o relatório da Fase 2.
Substitua todos os campos em `[colchetes]`.
Remova seções não aplicáveis (ex: APIs deprecated se não houver nenhuma).
Ordene os findings: CRITICAL → HIGH → MEDIUM → LOW.
Dentro de cada severidade, ordene por impacto (maior impacto primeiro).

---

```markdown
# Relatório de Auditoria Arquitetural
**Projeto:** [nome do diretório]
**Stack:** [Linguagem] + [Framework]
**Data:** [data de execução]
**Auditado por:** Claude Code — Skill refactor-arch

---

## Resumo Executivo

| Métrica | Valor |
|---|---|
| Arquivos analisados | [N] |
| Linhas de código | ~[N] |
| Total de findings | [N] |
| CRITICAL | [N] |
| HIGH | [N] |
| MEDIUM | [N] |
| LOW | [N] |
| Nível de maturidade atual | [1-5]/5 |
| Nível alvo após refatoração | [4]/5 |

**Avaliação geral:** [1-2 frases descrevendo o estado do projeto]

---

## Arquitetura Atual

**Estrutura de diretórios:**
```
[árvore de arquivos atual]
```

**Descrição:** [descrição da arquitetura atual — monolítica, parcialmente organizada, etc.]

**Pontos críticos:** [lista dos maiores problemas arquiteturais]

---

## Findings

### 🔴 CRITICAL

---

#### [AP-XX] [Nome do Anti-Pattern]
**Arquivo:** `[caminho/arquivo.py]`, linhas [N]-[M]
**Anti-pattern:** [ID do catálogo]

**Problema:**
[Descrição específica do problema encontrado neste arquivo — não genérica]

**Evidência:**
```[linguagem]
[trecho de código que evidencia o problema — máximo 10 linhas]
```

**Impacto:**
- [Impacto 1 específico para este projeto]
- [Impacto 2]

**Recomendação:**
[Ação específica para corrigir — referência ao playbook se aplicável]

---

[repetir bloco acima para cada finding CRITICAL]

### 🟠 HIGH

---

#### [AP-XX] [Nome do Anti-Pattern]
[mesma estrutura]

---

### 🟡 MEDIUM

---

#### [AP-XX] [Nome do Anti-Pattern]
[mesma estrutura]

---

### 🟢 LOW

---

#### [AP-XX] [Nome do Anti-Pattern]
**Arquivo:** `[caminho/arquivo.py]`, linha [N]
**Anti-pattern:** [ID do catálogo]

**Problema:** [Descrição breve]

**Recomendação:** [Ação simples]

---

## APIs Deprecated (se aplicável)

| API | Arquivo | Linha | Substituto |
|---|---|---|---|
| [api_deprecated()] | [arquivo.py] | [N] | [substituto()] |

---

## Estrutura Alvo (Pós-Refatoração)

```
[nome-do-projeto]/
├── .env.example
├── requirements.txt (ou package.json)
├── app.py (ou src/app.js)          ← composition root
└── src/
    ├── config/
    │   └── settings.py (ou settings.js)
    ├── models/
    │   ├── [dominio1]_model.py
    │   └── [dominio2]_model.py
    ├── controllers/
    │   ├── [dominio1]_controller.py
    │   └── [dominio2]_controller.py
    ├── routes/ (ou views/)
    │   └── [dominio]_routes.py
    └── middlewares/
        ├── error_handler.py
        └── validators.py
```

---

## Prioridade de Refatoração

| Prioridade | Finding | Esforço estimado |
|---|---|---|
| 1 | [AP-02] Credenciais hardcoded | Baixo (extrair para .env) |
| 2 | [AP-01] God Class | Alto (separar em módulos) |
| 3 | [AP-06] SQL Injection | Médio (parametrizar queries) |
| 4 | [AP-03] Lógica em routes | Alto (extrair controllers) |
| 5 | [AP-04] N+1 queries | Médio (JOIN ou eager loading) |
| ... | ... | ... |

---

*Relatório gerado automaticamente pela skill refactor-arch v1.0*
*Revisão humana obrigatória antes da execução da Fase 3*
```
