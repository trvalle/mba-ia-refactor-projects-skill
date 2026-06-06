# 04 — Guidelines de Arquitetura MVC

## Princípio Central

**Separação de responsabilidades:** cada camada tem uma e apenas uma razão para mudar.

```
Request → Route → Controller → Model → Database
                      ↓
                  Response
```

| Camada | Responsabilidade | O que NÃO deve fazer |
|---|---|---|
| **Route/View** | Receber request, chamar controller, retornar response | Lógica de negócio, acesso direto ao DB |
| **Controller** | Orquestrar o fluxo, chamar models, tratar erros | Queries SQL diretas, formatação HTTP |
| **Model** | Acesso a dados, queries, mapeamento de entidade | Lógica HTTP, formatação de response |
| **Middleware** | Cross-cutting concerns (auth, logging, validação, erros) | Lógica de domínio |
| **Config** | Centralizar variáveis de ambiente e configurações | Lógica de negócio |

---

## Estrutura Alvo: Python / Flask

```
projeto/
├── .env                    ← variáveis de ambiente (NÃO commitar)
├── .env.example            ← template do .env (commitar)
├── requirements.txt
├── app.py                  ← composition root (apenas inicialização)
└── src/
    ├── config/
    │   └── settings.py     ← lê .env, exporta config centralizada
    ├── database/
    │   └── connection.py   ← singleton de conexão com DB
    ├── models/
    │   ├── __init__.py
    │   ├── produto_model.py
    │   ├── usuario_model.py
    │   ├── pedido_model.py
    │   └── ...             ← 1 model por entidade/domínio
    ├── controllers/
    │   ├── __init__.py
    │   ├── produto_controller.py
    │   ├── usuario_controller.py
    │   └── ...             ← 1 controller por domínio
    ├── routes/
    │   ├── __init__.py
    │   ├── produto_routes.py
    │   ├── usuario_routes.py
    │   └── ...             ← Blueprint por domínio
    └── middlewares/
        ├── __init__.py
        ├── error_handler.py
        ├── auth.py
        └── validators.py
```

### app.py (composition root Flask)
```python
from flask import Flask
from src.config.settings import Config
from src.routes.produto_routes import produto_bp
from src.routes.usuario_routes import usuario_bp
from src.middlewares.error_handler import register_error_handlers

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Registrar Blueprints
    app.register_blueprint(produto_bp, url_prefix='/api/produtos')
    app.register_blueprint(usuario_bp, url_prefix='/api/usuarios')
    
    # Registrar middleware de erro
    register_error_handlers(app)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=Config.DEBUG)
```

### src/config/settings.py
```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-only-change-in-prod'
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'database.db'
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))
```

### src/models/produto_model.py
```python
from src.database.connection import get_db

class ProdutoModel:
    @staticmethod
    def find_all():
        db = get_db()
        return db.execute("SELECT * FROM produtos").fetchall()
    
    @staticmethod
    def find_by_id(produto_id: int):
        db = get_db()
        return db.execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()
    
    @staticmethod
    def create(nome: str, preco: float, estoque: int) -> int:
        db = get_db()
        cursor = db.execute(
            "INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)",
            (nome, preco, estoque)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def update_estoque(produto_id: int, quantidade: int):
        db = get_db()
        db.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (quantidade, produto_id)
        )
        db.commit()
```

### src/controllers/produto_controller.py
```python
from src.models.produto_model import ProdutoModel

class ProdutoController:
    @staticmethod
    def listar_produtos():
        produtos = ProdutoModel.find_all()
        return [dict(p) for p in produtos]
    
    @staticmethod
    def obter_produto(produto_id: int):
        produto = ProdutoModel.find_by_id(produto_id)
        if not produto:
            raise ValueError(f"Produto {produto_id} não encontrado")
        return dict(produto)
    
    @staticmethod
    def criar_produto(dados: dict):
        # Validação de negócio
        nome = dados.get('nome', '').strip()
        if not nome:
            raise ValueError("Nome do produto é obrigatório")
        preco = float(dados.get('preco', 0))
        if preco <= 0:
            raise ValueError("Preço deve ser positivo")
        estoque = int(dados.get('estoque', 0))
        
        produto_id = ProdutoModel.create(nome, preco, estoque)
        return {'id': produto_id, 'nome': nome, 'preco': preco, 'estoque': estoque}
```

### src/routes/produto_routes.py
```python
from flask import Blueprint, request, jsonify
from src.controllers.produto_controller import ProdutoController

produto_bp = Blueprint('produtos', __name__)

@produto_bp.route('/', methods=['GET'])
def listar():
    produtos = ProdutoController.listar_produtos()
    return jsonify(produtos), 200

@produto_bp.route('/<int:produto_id>', methods=['GET'])
def obter(produto_id):
    produto = ProdutoController.obter_produto(produto_id)
    return jsonify(produto), 200

@produto_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    if not dados:
        return jsonify({'erro': 'Body JSON obrigatório'}), 400
    produto = ProdutoController.criar_produto(dados)
    return jsonify(produto), 201
```

### src/middlewares/error_handler.py
```python
from flask import jsonify

def register_error_handlers(app):
    @app.errorhandler(ValueError)
    def handle_value_error(e):
        return jsonify({'erro': str(e)}), 400
    
    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({'erro': 'Recurso não encontrado'}), 404
    
    @app.errorhandler(500)
    def handle_server_error(e):
        # Log interno mas NÃO expõe stack trace
        app.logger.error(f"Erro interno: {e}")
        return jsonify({'erro': 'Erro interno do servidor'}), 500
```

---

## Estrutura Alvo: Node.js / Express

```
projeto/
├── .env
├── .env.example
├── package.json
└── src/
    ├── app.js              ← composition root
    ├── config/
    │   └── settings.js
    ├── database/
    │   └── connection.js
    ├── models/
    │   ├── productModel.js
    │   ├── userModel.js
    │   └── orderModel.js
    ├── controllers/
    │   ├── productController.js
    │   ├── userController.js
    │   └── orderController.js
    ├── routes/
    │   ├── index.js        ← agrega todos os routers
    │   ├── productRoutes.js
    │   ├── userRoutes.js
    │   └── orderRoutes.js
    └── middlewares/
        ├── errorHandler.js
        ├── auth.js
        └── validators.js
```

### src/app.js (composition root Express)
```javascript
const express = require('express')
const { config } = require('./config/settings')
const routes = require('./routes')
const errorHandler = require('./middlewares/errorHandler')

const app = express()

// Middlewares globais
app.use(express.json())
app.use(express.urlencoded({ extended: true }))

// Rotas
app.use('/api', routes)

// Error handler (sempre último)
app.use(errorHandler)

const PORT = config.PORT || 3000
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`)
})

module.exports = app
```

### src/config/settings.js
```javascript
require('dotenv').config()

const config = {
    PORT: process.env.PORT || 3000,
    DATABASE_URL: process.env.DATABASE_URL || './database.db',
    JWT_SECRET: process.env.JWT_SECRET,
    NODE_ENV: process.env.NODE_ENV || 'development'
}

// Validar variáveis obrigatórias
const required = ['JWT_SECRET']
required.forEach(key => {
    if (!config[key]) {
        throw new Error(`Variável de ambiente obrigatória não definida: ${key}`)
    }
})

module.exports = { config }
```

### src/models/productModel.js
```javascript
const { getDb } = require('../database/connection')

const ProductModel = {
    async findAll() {
        const db = getDb()
        return db.all('SELECT * FROM products')
    },
    
    async findById(id) {
        const db = getDb()
        return db.get('SELECT * FROM products WHERE id = ?', [id])
    },
    
    async create({ name, price, stock }) {
        const db = getDb()
        const result = await db.run(
            'INSERT INTO products (name, price, stock) VALUES (?, ?, ?)',
            [name, price, stock]
        )
        return result.lastID
    }
}

module.exports = ProductModel
```

### src/controllers/productController.js
```javascript
const ProductModel = require('../models/productModel')

const ProductController = {
    async listProducts(req, res, next) {
        try {
            const products = await ProductModel.findAll()
            res.status(200).json(products)
        } catch (err) {
            next(err)
        }
    },
    
    async getProduct(req, res, next) {
        try {
            const product = await ProductModel.findById(req.params.id)
            if (!product) {
                return res.status(404).json({ error: 'Produto não encontrado' })
            }
            res.status(200).json(product)
        } catch (err) {
            next(err)
        }
    },
    
    async createProduct(req, res, next) {
        try {
            const { name, price, stock } = req.body
            if (!name || price == null) {
                return res.status(400).json({ error: 'name e price são obrigatórios' })
            }
            const id = await ProductModel.create({ name, price: parseFloat(price), stock: parseInt(stock) || 0 })
            res.status(201).json({ id, name, price, stock })
        } catch (err) {
            next(err)
        }
    }
}

module.exports = ProductController
```

### src/middlewares/errorHandler.js
```javascript
function errorHandler(err, req, res, next) {
    // Log interno
    console.error(`[ERROR] ${err.message}`)
    
    // Não expõe stack trace em produção
    const isDev = process.env.NODE_ENV === 'development'
    
    res.status(err.status || 500).json({
        error: err.message || 'Erro interno do servidor',
        ...(isDev && { stack: err.stack })
    })
}

module.exports = errorHandler
```

---

## Regras de Ouro do MVC

1. **Models não conhecem HTTP** — nada de `request`, `response` ou `jsonify` em models
2. **Routes não fazem queries** — nada de `db.execute()` ou `db.query()` em routes
3. **Controllers não conhecem SQL** — chamam métodos do model, não escrevem queries
4. **Middlewares são stateless** — não guardam estado entre requests
5. **Config centralizada** — zero hardcoded em qualquer camada
6. **Um arquivo por responsabilidade** — cada model, controller e route em seu próprio arquivo
