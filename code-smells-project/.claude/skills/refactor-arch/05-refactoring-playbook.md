# 05 — Playbook de Refatoração

## Como usar este playbook

Para cada anti-pattern encontrado na Fase 2, aplique a transformação correspondente.
Sempre preservar a interface externa (endpoints, schemas de request/response).
Aplicar as transformações na ordem de prioridade: CRITICAL → HIGH → MEDIUM → LOW.

---

## PT-01 | Extrair Credenciais Hardcoded → .env

**Aplica para:** AP-02 (Hardcoded Credentials)
**Linguagem:** Python e Node.js

### BEFORE (Python)
```python
# app.py
app = Flask(__name__)
app.secret_key = 'minha-chave-super-secreta-123'
DATABASE = 'meu_banco.db'
JWT_SECRET = 'jwt-secret-hardcoded-value'
```

### AFTER (Python)
```python
# .env (NÃO commitar)
SECRET_KEY=gere-uma-chave-real-aqui
DATABASE_URL=meu_banco.db
JWT_SECRET=outro-segredo-real

# .env.example (commitar — sem valores reais)
SECRET_KEY=your-secret-key-here
DATABASE_URL=your-database-path.db
JWT_SECRET=your-jwt-secret-here

# src/config/settings.py
import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-insecure-default')
    DATABASE_URL = os.environ.get('DATABASE_URL', 'dev.db')
    JWT_SECRET = os.environ.get('JWT_SECRET')

# app.py
from src.config.settings import Config
app.config.from_object(Config)
```

### BEFORE (Node.js)
```javascript
// app.js
const SECRET = 'jwt-secret-hardcoded'
const DB_PATH = './production.db'
app.use(session({ secret: 'session-hardcoded' }))
```

### AFTER (Node.js)
```javascript
// .env
JWT_SECRET=your-jwt-secret-here
DB_PATH=./dev.db
SESSION_SECRET=your-session-secret-here

// src/config/settings.js
require('dotenv').config()
const config = {
    JWT_SECRET: process.env.JWT_SECRET,
    DB_PATH: process.env.DB_PATH || './dev.db',
    SESSION_SECRET: process.env.SESSION_SECRET
}
module.exports = { config }

// app.js
const { config } = require('./src/config/settings')
app.use(session({ secret: config.SESSION_SECRET }))
```

**Checklist:**
- [ ] `.env` criado com valores reais
- [ ] `.env.example` criado sem valores reais
- [ ] `.env` adicionado ao `.gitignore`
- [ ] Todas as ocorrências hardcoded substituídas por `config.*`

---

## PT-02 | Decompor God Class → Módulos por Domínio

**Aplica para:** AP-01 (God Class)
**Estratégia:** identificar domínios distintos no arquivo, extrair cada domínio para seu próprio model + controller

### BEFORE (Python — monolítico)
```python
# models.py — GOD FILE com 350 linhas
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# Domínio: Produtos
@app.route('/produtos', methods=['GET'])
def listar_produtos():
    conn = sqlite3.connect('db.db')
    produtos = conn.execute("SELECT * FROM produtos").fetchall()
    return jsonify([dict(p) for p in produtos])

@app.route('/produtos/<id>', methods=['GET'])
def get_produto(id):
    conn = sqlite3.connect('db.db')
    p = conn.execute("SELECT * FROM produtos WHERE id = ?", (id,)).fetchone()
    return jsonify(dict(p))

# Domínio: Usuários
@app.route('/usuarios', methods=['GET'])
def listar_usuarios():
    conn = sqlite3.connect('db.db')
    users = conn.execute("SELECT * FROM usuarios").fetchall()
    return jsonify([dict(u) for u in users])

# [mais 300 linhas misturando pedidos, autenticação, etc.]
```

### AFTER (Python — MVC)
```python
# src/models/produto_model.py
from src.database.connection import get_db

class ProdutoModel:
    @staticmethod
    def find_all():
        return get_db().execute("SELECT * FROM produtos").fetchall()
    
    @staticmethod
    def find_by_id(produto_id):
        return get_db().execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()

# src/controllers/produto_controller.py
from src.models.produto_model import ProdutoModel

class ProdutoController:
    @staticmethod
    def listar():
        return [dict(p) for p in ProdutoModel.find_all()]
    
    @staticmethod
    def obter(produto_id):
        p = ProdutoModel.find_by_id(produto_id)
        if not p:
            raise ValueError("Produto não encontrado")
        return dict(p)

# src/routes/produto_routes.py
from flask import Blueprint, jsonify
from src.controllers.produto_controller import ProdutoController

produto_bp = Blueprint('produtos', __name__)

@produto_bp.route('/', methods=['GET'])
def listar():
    return jsonify(ProdutoController.listar()), 200

@produto_bp.route('/<int:produto_id>', methods=['GET'])
def obter(produto_id):
    return jsonify(ProdutoController.obter(produto_id)), 200
```

### BEFORE (Node.js — God File)
```javascript
// GodManager.js — 400+ linhas com tudo misturado
const express = require('express')
const db = require('sqlite3')
const app = express()

app.get('/courses', (req, res) => {
    db.all("SELECT * FROM courses", (err, rows) => {
        if (err) return res.status(500).send(err)
        res.json(rows)
    })
})

app.post('/enroll', (req, res) => {
    // lógica de matrícula inline
    // validação inline
    // query inline
    // email inline
})
// [mais 300 linhas...]
```

### AFTER (Node.js — MVC)
```javascript
// src/models/courseModel.js
const { getDb } = require('../database/connection')

const CourseModel = {
    async findAll() {
        return getDb().all('SELECT * FROM courses')
    },
    async findById(id) {
        return getDb().get('SELECT * FROM courses WHERE id = ?', [id])
    }
}
module.exports = CourseModel

// src/controllers/courseController.js
const CourseModel = require('../models/courseModel')

const CourseController = {
    async list(req, res, next) {
        try {
            const courses = await CourseModel.findAll()
            res.json(courses)
        } catch (err) { next(err) }
    }
}
module.exports = CourseController

// src/routes/courseRoutes.js
const router = require('express').Router()
const CourseController = require('../controllers/courseController')

router.get('/', CourseController.list)
module.exports = router
```

---

## PT-03 | Parametrizar Queries SQL (SQL Injection → Prepared Statements)

**Aplica para:** AP-06 (SQL Injection)

### BEFORE (Python)
```python
# VULNERÁVEL
nome = request.get_json()['nome']
query = "SELECT * FROM usuarios WHERE nome = '" + nome + "'"
cursor.execute(query)

# VULNERÁVEL — f-string
produto_id = request.args.get('id')
cursor.execute(f"SELECT * FROM produtos WHERE id = {produto_id}")
```

### AFTER (Python)
```python
# SEGURO — parâmetros posicionais
dados = request.get_json()
nome = dados.get('nome')
cursor.execute("SELECT * FROM usuarios WHERE nome = ?", (nome,))

# SEGURO — SQLite e psycopg2
produto_id = request.args.get('id')
cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))

# SEGURO — psycopg2 usa %s (não f-string)
cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
```

### BEFORE (Node.js)
```javascript
// VULNERÁVEL
const id = req.params.id
db.query("SELECT * FROM users WHERE id = " + id)

// VULNERÁVEL — template literal
db.query(`DELETE FROM orders WHERE id = ${orderId}`)
```

### AFTER (Node.js)
```javascript
// SEGURO — node-sqlite3
const id = req.params.id
db.get("SELECT * FROM users WHERE id = ?", [id])

// SEGURO — node-postgres
db.query("SELECT * FROM users WHERE id = $1", [id])

// SEGURO — mysql2
db.query("DELETE FROM orders WHERE id = ?", [orderId])
```

---

## PT-04 | Extrair Lógica de Negócio de Routes → Controllers

**Aplica para:** AP-03 (Lógica em Routes)

### BEFORE (Python)
```python
@app.route('/pedidos', methods=['POST'])
def criar_pedido():
    dados = request.get_json()
    # LÓGICA DE NEGÓCIO NO HANDLER
    produto = db.execute("SELECT * FROM produtos WHERE id = ?", 
                         (dados['produto_id'],)).fetchone()
    if produto['estoque'] < dados['quantidade']:
        return jsonify({'erro': 'Estoque insuficiente'}), 400
    total = produto['preco'] * dados['quantidade']
    if dados['quantidade'] > 10:
        total *= 0.9
    db.execute("INSERT INTO pedidos (produto_id, quantidade, total) VALUES (?, ?, ?)",
               (dados['produto_id'], dados['quantidade'], total))
    db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
               (dados['quantidade'], dados['produto_id']))
    db.commit()
    return jsonify({'total': total}), 201
```

### AFTER (Python)
```python
# src/models/pedido_model.py
class PedidoModel:
    @staticmethod
    def create(produto_id, quantidade, total):
        db = get_db()
        cursor = db.execute(
            "INSERT INTO pedidos (produto_id, quantidade, total) VALUES (?, ?, ?)",
            (produto_id, quantidade, total)
        )
        db.commit()
        return cursor.lastrowid

# src/controllers/pedido_controller.py
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel

DESCONTO_QUANTIDADE_MINIMA = 10
FATOR_DESCONTO = 0.9

class PedidoController:
    @staticmethod
    def criar_pedido(dados: dict):
        produto_id = dados.get('produto_id')
        quantidade = int(dados.get('quantidade', 0))
        
        produto = ProdutoModel.find_by_id(produto_id)
        if not produto:
            raise ValueError("Produto não encontrado")
        if produto['estoque'] < quantidade:
            raise ValueError("Estoque insuficiente")
        
        total = produto['preco'] * quantidade
        if quantidade > DESCONTO_QUANTIDADE_MINIMA:
            total *= FATOR_DESCONTO
        
        pedido_id = PedidoModel.create(produto_id, quantidade, total)
        ProdutoModel.update_estoque(produto_id, quantidade)
        
        return {'id': pedido_id, 'total': total}

# src/routes/pedido_routes.py
@pedido_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    if not dados:
        return jsonify({'erro': 'Body obrigatório'}), 400
    resultado = PedidoController.criar_pedido(dados)
    return jsonify(resultado), 201
```

---

## PT-05 | Corrigir N+1 Query → JOIN ou Carregamento em Lote

**Aplica para:** AP-04 (N+1 Query Problem)

### BEFORE (Python)
```python
# N+1: 1 query para pedidos + N queries para itens
pedidos = db.execute("SELECT * FROM pedidos").fetchall()
resultado = []
for pedido in pedidos:
    itens = db.execute(
        "SELECT * FROM itens_pedido WHERE pedido_id = ?", 
        (pedido['id'],)
    ).fetchall()
    p = dict(pedido)
    p['itens'] = [dict(i) for i in itens]
    resultado.append(p)
```

### AFTER (Python) — opção 1: JOIN
```python
# 1 query com JOIN
pedidos_com_itens = db.execute("""
    SELECT p.*, i.id as item_id, i.produto_id, i.quantidade, i.preco_unit
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
""").fetchall()

# Agrupar no Python
from collections import defaultdict
agrupado = defaultdict(lambda: {'itens': []})
for row in pedidos_com_itens:
    pid = row['id']
    if 'id' not in agrupado[pid]:
        agrupado[pid].update({k: row[k] for k in ['id', 'total', 'status']})
    if row['item_id']:
        agrupado[pid]['itens'].append({
            'id': row['item_id'],
            'produto_id': row['produto_id'],
            'quantidade': row['quantidade']
        })
resultado = list(agrupado.values())
```

### AFTER (Python) — opção 2: IN clause
```python
# 2 queries (muito melhor que N+1)
pedidos = db.execute("SELECT * FROM pedidos").fetchall()
pedido_ids = [p['id'] for p in pedidos]

placeholders = ','.join(['?' for _ in pedido_ids])
itens = db.execute(
    f"SELECT * FROM itens_pedido WHERE pedido_id IN ({placeholders})",
    pedido_ids
).fetchall()

# Indexar itens por pedido_id
itens_por_pedido = defaultdict(list)
for item in itens:
    itens_por_pedido[item['pedido_id']].append(dict(item))

resultado = []
for pedido in pedidos:
    p = dict(pedido)
    p['itens'] = itens_por_pedido.get(p['id'], [])
    resultado.append(p)
```

### BEFORE (Node.js)
```javascript
// N+1
const orders = await db.all('SELECT * FROM orders')
for (const order of orders) {
    order.items = await db.all(
        'SELECT * FROM order_items WHERE order_id = ?', [order.id]
    )
}
```

### AFTER (Node.js)
```javascript
// JOIN único
const rows = await db.all(`
    SELECT o.*, oi.id as item_id, oi.product_id, oi.quantity
    FROM orders o
    LEFT JOIN order_items oi ON oi.order_id = o.id
`)
// Agrupar com reduce
const orders = rows.reduce((acc, row) => {
    if (!acc[row.id]) {
        acc[row.id] = { id: row.id, status: row.status, items: [] }
    }
    if (row.item_id) {
        acc[row.id].items.push({ id: row.item_id, productId: row.product_id })
    }
    return acc
}, {})
return Object.values(orders)
```

---

## PT-06 | Centralizar Error Handling → Middleware

**Aplica para:** AP-07 (Error Handling Inadequado)

### BEFORE (Python — erros espalhados)
```python
@app.route('/produtos/<id>')
def get_produto(id):
    produto = db.execute("SELECT * FROM produtos WHERE id = ?", (id,)).fetchone()
    if not produto:
        return "Não encontrado", 404  # formato inconsistente
    return jsonify(dict(produto))

@app.route('/usuarios/<id>')
def get_usuario(id):
    try:
        user = db.execute("SELECT * FROM usuarios WHERE id = ?", (id,)).fetchone()
        return jsonify(dict(user))
    except Exception as e:
        return str(e), 500  # stack trace exposto!
```

### AFTER (Python — centralizado)
```python
# src/middlewares/error_handler.py
from flask import jsonify
import logging

logger = logging.getLogger(__name__)

def register_error_handlers(app):
    @app.errorhandler(ValueError)
    def handle_value_error(e):
        return jsonify({'erro': str(e), 'tipo': 'validation_error'}), 400
    
    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({'erro': 'Recurso não encontrado'}), 404
    
    @app.errorhandler(Exception)
    def handle_generic_error(e):
        logger.error(f"Erro não tratado: {e}", exc_info=True)
        return jsonify({'erro': 'Erro interno do servidor'}), 500

# src/routes/produto_routes.py — limpo
@produto_bp.route('/<int:produto_id>', methods=['GET'])
def obter(produto_id):
    produto = ProdutoController.obter(produto_id)  # lança ValueError se não encontrar
    return jsonify(produto), 200
# ValueError é capturado automaticamente pelo error_handler
```

### BEFORE (Node.js — erros espalhados)
```javascript
app.get('/courses/:id', async (req, res) => {
    try {
        const course = await db.get('SELECT...')
        res.json(course)
    } catch (err) {
        console.error(err)
        res.status(500).send(err.message)  // expõe detalhes internos
    }
})
```

### AFTER (Node.js — centralizado)
```javascript
// src/middlewares/errorHandler.js
function errorHandler(err, req, res, next) {
    console.error(`[${new Date().toISOString()}] ERROR:`, err.message)
    const status = err.status || err.statusCode || 500
    res.status(status).json({
        erro: status < 500 ? err.message : 'Erro interno do servidor',
        ...(process.env.NODE_ENV === 'development' && { detalhes: err.stack })
    })
}
module.exports = errorHandler

// src/routes/courseRoutes.js — limpo com next(err)
router.get('/:id', async (req, res, next) => {
    try {
        const course = await CourseController.getById(req.params.id)
        res.json(course)
    } catch (err) {
        next(err)  // delega para errorHandler
    }
})
```

---

## PT-07 | Eliminar Código Duplicado → Abstrações

**Aplica para:** AP-08 (DRY Violation)

### BEFORE (Python — conexão duplicada)
```python
def get_produtos():
    conn = sqlite3.connect('database.db')  # duplicado em 10 funções
    conn.row_factory = sqlite3.Row
    return conn.execute("SELECT * FROM produtos").fetchall()

def criar_usuario(dados):
    conn = sqlite3.connect('database.db')  # duplicado
    conn.row_factory = sqlite3.Row
    conn.execute("INSERT INTO usuarios ...", (...))
    conn.commit()
```

### AFTER (Python — singleton de conexão)
```python
# src/database/connection.py
import sqlite3
from flask import g, current_app

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE_URL'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db_commands(app):
    app.teardown_appcontext(close_db)
```

### BEFORE (Node.js — validação duplicada)
```javascript
// Em cada route:
app.post('/courses', (req, res) => {
    if (!req.headers.authorization) {
        return res.status(401).json({ error: 'Token obrigatório' })
    }
    // ...
})
app.post('/enroll', (req, res) => {
    if (!req.headers.authorization) {
        return res.status(401).json({ error: 'Token obrigatório' })  // duplicado
    }
    // ...
})
```

### AFTER (Node.js — middleware reutilizável)
```javascript
// src/middlewares/auth.js
function requireAuth(req, res, next) {
    const token = req.headers.authorization?.replace('Bearer ', '')
    if (!token) {
        return res.status(401).json({ error: 'Token de autenticação obrigatório' })
    }
    // validar token...
    next()
}
module.exports = { requireAuth }

// src/routes/courseRoutes.js — limpo
const { requireAuth } = require('../middlewares/auth')
router.post('/', requireAuth, CourseController.create)
router.post('/enroll', requireAuth, EnrollController.create)
```

---

## PT-08 | Adicionar Validação de Entrada nas Rotas

**Aplica para:** AP-05 (Ausência de Validação)

### BEFORE (Python)
```python
@app.route('/produtos', methods=['POST'])
def criar():
    dados = request.get_json()
    # DIRETO NO DB sem validação — possível crash
    db.execute("INSERT INTO produtos (nome, preco) VALUES (?, ?)",
               (dados['nome'], dados['preco']))
```

### AFTER (Python)
```python
# src/middlewares/validators.py
def validate_required_fields(dados: dict, campos: list) -> tuple[bool, str]:
    for campo in campos:
        if campo not in dados or dados[campo] is None:
            return False, f"Campo obrigatório ausente: '{campo}'"
        if isinstance(dados[campo], str) and not dados[campo].strip():
            return False, f"Campo '{campo}' não pode ser vazio"
    return True, ""

def validate_positive_number(valor, nome: str) -> tuple[bool, str]:
    try:
        num = float(valor)
        if num <= 0:
            return False, f"'{nome}' deve ser um número positivo"
        return True, ""
    except (TypeError, ValueError):
        return False, f"'{nome}' deve ser um número válido"

# src/routes/produto_routes.py — com validação
@produto_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    if not dados:
        return jsonify({'erro': 'Body JSON obrigatório'}), 400
    
    ok, msg = validate_required_fields(dados, ['nome', 'preco'])
    if not ok:
        return jsonify({'erro': msg}), 400
    
    ok, msg = validate_positive_number(dados['preco'], 'preco')
    if not ok:
        return jsonify({'erro': msg}), 400
    
    produto = ProdutoController.criar(dados)
    return jsonify(produto), 201
```

### BEFORE (Node.js)
```javascript
app.post('/users', async (req, res) => {
    const { name, email } = req.body  // sem validação
    await db.run('INSERT INTO users (name, email) VALUES (?, ?)', [name, email])
    res.status(201).json({ name, email })
})
```

### AFTER (Node.js)
```javascript
// src/middlewares/validators.js
function validateBody(requiredFields) {
    return (req, res, next) => {
        const missing = requiredFields.filter(f => !req.body[f] && req.body[f] !== 0)
        if (missing.length > 0) {
            return res.status(400).json({ 
                erro: `Campos obrigatórios ausentes: ${missing.join(', ')}` 
            })
        }
        next()
    }
}
module.exports = { validateBody }

// src/routes/userRoutes.js
const { validateBody } = require('../middlewares/validators')
router.post('/', validateBody(['name', 'email']), UserController.create)
```

---

## Checklist de Refatoração Completa

Após aplicar todos os padrões, verifique:

### Estrutura
- [ ] Diretórios `models/`, `controllers/`, `routes/`, `middlewares/`, `config/` criados
- [ ] Entry point (app.py ou app.js) é apenas composition root
- [ ] Um arquivo por domínio em cada camada

### Segurança
- [ ] Zero credenciais hardcoded no código
- [ ] `.env` criado, `.env.example` commitado, `.env` no `.gitignore`
- [ ] Todas as queries usam prepared statements / parâmetros posicionais

### Arquitetura
- [ ] Models: apenas acesso a dados, zero HTTP
- [ ] Controllers: apenas lógica de negócio, zero SQL direto
- [ ] Routes: apenas roteamento, chama controller, retorna response
- [ ] Error handler global registrado

### Qualidade
- [ ] N+1 queries eliminadas
- [ ] Validação de entrada em todas as rotas POST/PUT/PATCH
- [ ] Código duplicado abstraído em funções/middlewares

### Validação Final
- [ ] `pip install -r requirements.txt` ou `npm install` sem erros
- [ ] App boota sem erros
- [ ] Todos os endpoints originais respondem com status correto
- [ ] Zero CRITICAL findings remanescentes
- [ ] Zero HIGH findings remanescentes
