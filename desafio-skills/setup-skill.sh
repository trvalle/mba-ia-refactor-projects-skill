#!/bin/bash
# setup-skill.sh
# Executa na raiz do repositório desafio-skills/
# Cria a estrutura .claude/skills/refactor-arch/ nos 3 projetos

set -e

SKILL_DIR=".claude/skills/refactor-arch"
SOURCE_DIR="code-smells-project/$SKILL_DIR"

echo "==================================="
echo "Setup: Skill refactor-arch"
echo "==================================="

# Verificar que está na raiz do repositório
if [ ! -d "code-smells-project" ] || [ ! -d "ecommerce-api-legacy" ] || [ ! -d "task-manager-api" ]; then
    echo "ERRO: Execute este script na raiz do repositório desafio-skills/"
    exit 1
fi

# Criar estrutura no Projeto 1 (source of truth)
echo ""
echo "→ Criando skill em code-smells-project/"
mkdir -p "code-smells-project/$SKILL_DIR"
cp SKILL.md "code-smells-project/$SKILL_DIR/"
cp 01-project-analysis.md "code-smells-project/$SKILL_DIR/"
cp 02-antipatterns-catalog.md "code-smells-project/$SKILL_DIR/"
cp 03-audit-report-template.md "code-smells-project/$SKILL_DIR/"
cp 04-mvc-guidelines.md "code-smells-project/$SKILL_DIR/"
cp 05-refactoring-playbook.md "code-smells-project/$SKILL_DIR/"

# Criar pasta reports no Projeto 1
mkdir -p "code-smells-project/reports"
echo "  ✓ Skill criada"
echo "  ✓ Pasta reports/ criada"

# Copiar para Projeto 2
echo ""
echo "→ Copiando skill para ecommerce-api-legacy/"
mkdir -p "ecommerce-api-legacy/$SKILL_DIR"
cp -r "code-smells-project/$SKILL_DIR/"* "ecommerce-api-legacy/$SKILL_DIR/"
mkdir -p "ecommerce-api-legacy/reports"
echo "  ✓ Skill copiada"
echo "  ✓ Pasta reports/ criada"

# Copiar para Projeto 3
echo ""
echo "→ Copiando skill para task-manager-api/"
mkdir -p "task-manager-api/$SKILL_DIR"
cp -r "code-smells-project/$SKILL_DIR/"* "task-manager-api/$SKILL_DIR/"
mkdir -p "task-manager-api/reports"
echo "  ✓ Skill copiada"
echo "  ✓ Pasta reports/ criada"

# Criar .gitignore para o .env em cada projeto
for proj in code-smells-project ecommerce-api-legacy task-manager-api; do
    if [ ! -f "$proj/.gitignore" ]; then
        echo ".env" > "$proj/.gitignore"
        echo "node_modules/" >> "$proj/.gitignore"
        echo "__pycache__/" >> "$proj/.gitignore"
        echo "*.pyc" >> "$proj/.gitignore"
        echo "venv/" >> "$proj/.gitignore"
        echo "  ✓ .gitignore criado em $proj/"
    else
        # Adicionar .env se não existir
        grep -q "^\.env$" "$proj/.gitignore" || echo ".env" >> "$proj/.gitignore"
        echo "  ✓ .env adicionado ao .gitignore em $proj/"
    fi
done

echo ""
echo "==================================="
echo "Setup completo!"
echo ""
echo "Próximos passos:"
echo ""
echo "  1. cd code-smells-project"
echo "     claude \"/refactor-arch\""
echo ""
echo "  2. cd ../ecommerce-api-legacy"
echo "     claude \"/refactor-arch\""
echo ""
echo "  3. cd ../task-manager-api"
echo "     claude \"/refactor-arch\""
echo "==================================="
