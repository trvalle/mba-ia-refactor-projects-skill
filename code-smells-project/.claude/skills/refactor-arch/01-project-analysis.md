# 01 — Heurísticas de Análise de Projeto

## Detecção de Linguagem

### Python
- **Sinais:** arquivos `.py`, `requirements.txt`, `Pipfile`, `pyproject.toml`, `setup.py`
- **Versão:** `python_requires` em setup.py, `.python-version`, `Pipfile` header
- **Confirmar:** shebang `#!/usr/bin/env python3` ou `import sys; sys.version`

### Node.js / JavaScript / TypeScript
- **Sinais:** `package.json`, `node_modules/`, arquivos `.js` ou `.ts`
- **Versão:** campo `engines.node` em package.json, `.nvmrc`, `.node-version`
- **TypeScript:** `tsconfig.json`, arquivos `.ts`, `@types/` em devDependencies

### Outros (referência para agnósticismo)
- **Ruby:** `Gemfile`, `*.rb`, `config.ru`
- **Go:** `go.mod`, `*.go`
- **Java:** `pom.xml`, `build.gradle`, `*.java`
- **PHP:** `composer.json`, `*.php`

---

## Detecção de Framework Web

### Python
| Sinal de Detecção | Framework |
|---|---|
| `from flask import Flask` ou `import flask` | Flask |
| `from django.db import models` | Django |
| `from fastapi import FastAPI` | FastAPI |
| `from aiohttp import web` | aiohttp |
| `from tornado.web import Application` | Tornado |

**Versão Flask:** `flask --version`, `pip show flask`, ou `Flask.__version__` no código

### Node.js
| Sinal de Detecção | Framework |
|---|---|
| `require('express')` ou `import express` | Express |
| `require('fastify')` | Fastify |
| `require('koa')` | Koa |
| `require('@nestjs/core')` | NestJS |
| `require('hapi')` ou `@hapi/hapi` | Hapi |

**Versão Express:** campo `dependencies.express` em package.json

---

## Detecção de Banco de Dados

### Python
| Sinal | Banco | Método de Acesso |
|---|---|---|
| `import sqlite3` | SQLite | Driver nativo |
| `psycopg2` em requirements | PostgreSQL | Driver direto |
| `pymysql` ou `mysql-connector` | MySQL | Driver direto |
| `from flask_sqlalchemy import SQLAlchemy` | Variado | ORM (SQLAlchemy) |
| `import sqlalchemy` | Variado | ORM |
| `pymongo` | MongoDB | Driver direto |
| `redis` | Redis | Driver direto |

### Node.js
| Sinal | Banco | Método de Acesso |
|---|---|---|
| `require('sqlite3')` | SQLite | Driver direto |
| `require('pg')` | PostgreSQL | Driver direto |
| `require('mysql2')` ou `require('mysql')` | MySQL | Driver direto |
| `require('sequelize')` | Variado | ORM |
| `require('mongoose')` | MongoDB | ODM |
| `require('knex')` | Variado | Query Builder |
| `require('prisma')` | Variado | ORM moderno |

---

## Mapeamento de Arquitetura Atual

### Padrões Comuns de Arquitetura Ruim (o que você vai encontrar)

#### Monolítica Plana
- **Sinal:** 1-5 arquivos na raiz, sem subdiretórios de domínio
- **Características:** app.py + models.py + controllers.py, ou index.js único
- **Exemplo:** `app.py` com 500+ linhas contendo routes, queries e lógica

#### MVC Parcial / Incompleto
- **Sinal:** diretórios models/, routes/ existem mas controllers está ausente ou misturado
- **Características:** lógica de negócio espalhada entre routes e models
- **Exemplo:** `routes/users.js` com queries SQL diretas

#### Serviços sem Camadas
- **Sinal:** diretório services/ existe mas sem separação clara de responsabilidades
- **Características:** services fazendo HTTP, DB e lógica de negócio juntos

### Escala de Maturidade Arquitetural
```
1 — Monolítica total (tudo em 1-2 arquivos)
2 — Separação mínima (app + models + routes no mesmo nível)
3 — MVC parcial (estrutura existe mas responsabilidades vazam)
4 — MVC completo (separação clara de camadas)
5 — Clean/Hexagonal (portas e adaptadores, DI, testável)
```

---

## Detecção de Domínio da Aplicação

Analise nomes de arquivos, nomes de tabelas, nomes de rotas e comentários:

| Palavras-chave encontradas | Domínio |
|---|---|
| produto, pedido, carrinho, checkout, pagamento, estoque | E-commerce |
| curso, aluno, lição, módulo, progresso, matrícula, enrollment | LMS (Learning Management System) |
| tarefa, task, projeto, board, kanban, sprint, deadline | Task Manager |
| usuário, auth, login, token, permissão, role | Auth/IAM |
| relatório, dashboard, métrica, analytics | BI/Analytics |

---

## Identificação de Tabelas de Banco de Dados

### Python — SQLite/SQL direto
Procurar por:
```python
# Padrões de CREATE TABLE
"CREATE TABLE"
"CREATE TABLE IF NOT EXISTS"
# Padrões de referência de tabela em queries
"SELECT * FROM <nome>"
"INSERT INTO <nome>"
"UPDATE <nome>"
```

### Python — SQLAlchemy ORM
```python
class NomeDaTabela(db.Model):
    __tablename__ = 'nome_da_tabela'
```

### Node.js — SQL direto
```javascript
"CREATE TABLE"
db.run("SELECT * FROM <nome>")
pool.query("INSERT INTO <nome>")
```

### Node.js — Sequelize
```javascript
const Model = sequelize.define('nome_da_tabela', {...})
```

---

## Métricas de Resumo

Ao finalizar a análise, calcule:

```
Arquivos analisados = total de arquivos .py / .js / .ts (excluindo testes, migrations, configs)
Linhas de código = soma das linhas de todos os arquivos analisados
Complexidade estimada = (linhas / arquivos) → acima de 200 = alta concentração (God File candidate)
Nível de separação = número de diretórios de domínio / número total de arquivos
```

---

## APIs Deprecated por Framework/Versão

### Flask (Python)
| API Deprecated | Versão que deprecou | Substituto |
|---|---|---|
| `flask.json.jsonify` com `sort_keys` | Flask 2.2 | Configurar `JSON_SORT_KEYS = False` |
| `before_first_request` decorator | Flask 2.3 | Use `with app.app_context()` no startup |
| `PROPAGATE_EXCEPTIONS` config key | Flask 2.0 | Não necessário com TESTING=True |
| `flask.ext.*` imports | Flask 1.0 | Use import direto do pacote |

### Express (Node.js)
| API Deprecated | Versão que deprecou | Substituto |
|---|---|---|
| `res.json(status, body)` | Express 4 | `res.status(N).json(body)` |
| `app.del()` | Express 4 | `app.delete()` |
| `req.param()` | Express 4 | `req.params`, `req.query`, `req.body` |
| `res.send(status)` com número | Express 4 | `res.sendStatus(N)` |
| `express.bodyParser()` | Express 4 | `express.json()` + `express.urlencoded()` |
| `express.compress()` | Express 4 | Pacote `compression` separado |
| `express.favicon()` | Express 4 | Pacote `serve-favicon` separado |
| `express.logger()` | Express 4 | Pacote `morgan` separado |
| `express.cookieSession()` | Express 4 | Pacote `cookie-session` separado |

### Node.js Core
| API Deprecated | Contexto |
|---|---|
| `require('url').parse()` | Use `new URL()` |
| Callback-style `fs.*` sem promisify | Use `fs.promises.*` |
| `new Buffer()` | Use `Buffer.from()` / `Buffer.alloc()` |
