# 02 — Catálogo de Anti-Patterns

## Como usar este catálogo

Para cada arquivo do projeto, verifique cada anti-pattern abaixo.
Registre TODAS as ocorrências com arquivo e linha(s) exatos.
Um mesmo arquivo pode ter múltiplos anti-patterns.

---

## AP-01 | God Class / God File
**Severidade:** CRITICAL

### O que é
Um único arquivo ou classe que concentra responsabilidades de múltiplas camadas: acesso a banco, lógica de negócio, validação, roteamento e formatação de resposta — tudo junto.

### Sinais de Detecção
- Arquivo com mais de 200 linhas misturando imports de DB + imports de HTTP framework
- Classe com mais de 10 métodos públicos cobrindo domínios diferentes
- Arquivo único que define rotas, acessa banco E processa lógica de negócio
- Funções com mais de 50 linhas que fazem query + processamento + retorno HTTP

**Python — sinais concretos:**
```python
# Mesmo arquivo contém TODOS estes elementos:
import sqlite3          # ou outro DB driver
from flask import Flask, request, jsonify
# + definição de rotas (@app.route)
# + queries SQL diretas dentro dos handlers
# + validações de negócio
# + formatação de resposta
```

**Node.js — sinais concretos:**
```javascript
// Mesmo arquivo contém:
const express = require('express')
const db = require('sqlite3') // ou outro DB
// + app.get/post/put/delete definidos aqui
// + db.query() dentro dos handlers
// + validações de negócio inline
```

### Impacto
- Impossível testar em isolamento — um teste de lógica precisa de conexão real com DB
- Qualquer mudança em queries afeta o roteamento e vice-versa
- Onboarding de novos devs custa 3-5x mais tempo

---

## AP-02 | Hardcoded Credentials / Secrets
**Severidade:** CRITICAL

### O que é
Credenciais, chaves secretas, senhas ou tokens escritos diretamente no código-fonte.

### Sinais de Detecção
Strings que correspondem a qualquer dos padrões abaixo em arquivos .py ou .js:

```
SECRET_KEY = "..."
app.secret_key = "..."
password = "..."         (não sendo uma variável de config)
senha = "..."
DATABASE_URL = "postgres://user:pass@..."
JWT_SECRET = "..."
API_KEY = "..."
token = "abc123..."      (string literal longa)
```

**Python:**
```python
# CRÍTICO — qualquer destes:
app.secret_key = 'minha-chave-super-secreta-123'
SECRET_KEY = 'hardcoded-value'
DB_PASSWORD = 'admin123'
conn = sqlite3.connect('file.db')  # OK se for SQLite local de dev
conn = psycopg2.connect("host=prod user=admin password=senha123")  # CRÍTICO
```

**Node.js:**
```javascript
// CRÍTICO — qualquer destes:
const SECRET = 'jwt-secret-hardcoded'
app.use(session({ secret: 'hardcoded-secret' }))
const connectionString = 'postgresql://admin:senha@prod-server/db'
```

### Impacto
- Exposição de credenciais em repositórios públicos
- Rotação de credenciais exige redeployment
- Violação de compliance (LGPD, PCI-DSS, SOC2)

---

## AP-03 | Lógica de Negócio em Controllers/Routes
**Severidade:** HIGH

### O que é
Regras de negócio complexas implementadas diretamente nas funções de route handler, em vez de em uma camada de serviço/model dedicada.

### Sinais de Detecção
- Route handler com mais de 30 linhas
- Múltiplas queries SQL dentro de um único handler
- Cálculos de desconto, verificações de estoque, regras de validação dentro de routes
- Loops de processamento de dados dentro de handlers

**Python:**
```python
@app.route('/pedidos', methods=['POST'])
def criar_pedido():
    # SINAL: handler com lógica de negócio pesada
    dados = request.get_json()
    # verificação de estoque inline
    produto = db.execute("SELECT * FROM produtos WHERE id = ?", (dados['produto_id'],))
    if produto['estoque'] < dados['quantidade']:
        return jsonify({'erro': 'sem estoque'}), 400
    # cálculo de preço inline
    total = produto['preco'] * dados['quantidade']
    if dados['quantidade'] > 10:
        total = total * 0.9  # desconto 10%
    # criação do pedido inline
    db.execute("INSERT INTO pedidos ...", (...))
    # atualização de estoque inline
    db.execute("UPDATE produtos SET estoque = estoque - ?", (dados['quantidade'],))
    return jsonify({'total': total}), 201
```

**Node.js:**
```javascript
app.post('/checkout', (req, res) => {
    // SINAL: múltiplas responsabilidades no handler
    const { userId, items } = req.body
    // validação de negócio
    // cálculo de total
    // verificação de crédito
    // criação de pedido
    // envio de email
    // tudo inline aqui
})
```

### Impacto
- Impossível reusar lógica de negócio em outros contextos (ex: CLI, workers)
- Testes unitários exigem mock de HTTP framework
- Violação do princípio Single Responsibility

---

## AP-04 | N+1 Query Problem
**Severidade:** HIGH

### O que é
Para cada item de uma lista, uma query adicional é executada — resultando em 1 query para a lista + N queries para os detalhes de cada item.

### Sinais de Detecção
- Loop `for` ou `forEach` contendo `db.execute()`, `db.query()` ou chamada de ORM
- Função que busca lista e depois busca detalhes de cada item separadamente

**Python:**
```python
# SINAL: query dentro de loop
pedidos = db.execute("SELECT * FROM pedidos").fetchall()
for pedido in pedidos:
    # N+1: uma query por pedido
    itens = db.execute("SELECT * FROM itens WHERE pedido_id = ?", (pedido['id'],)).fetchall()
    pedido['itens'] = itens
```

**Node.js:**
```javascript
// SINAL: await/callback com query dentro de forEach/map
const orders = await db.query('SELECT * FROM orders')
for (const order of orders.rows) {
    // N+1: uma query por order
    const items = await db.query('SELECT * FROM order_items WHERE order_id = $1', [order.id])
    order.items = items.rows
}
```

### Impacto
- Performance degrada linearmente com volume de dados
- 100 pedidos = 101 queries ao banco
- Em produção com milhares de registros: timeout e lentidão crítica

---

## AP-05 | Ausência de Validação de Entrada
**Severidade:** HIGH

### O que é
Dados do request (body, params, query) são usados diretamente em queries ou lógica sem validação de tipo, presença ou formato.

### Sinais de Detecção
- `request.get_json()` ou `req.body` usado diretamente em query sem verificação
- Ausência de verificação de campos obrigatórios
- Ausência de verificação de tipos (string usada como int, etc.)

**Python:**
```python
@app.route('/usuarios', methods=['POST'])
def criar_usuario():
    dados = request.get_json()
    # SINAL: uso direto sem validação
    db.execute("INSERT INTO usuarios (nome, email) VALUES (?, ?)",
               (dados['nome'], dados['email']))  # KeyError possível
    # Sem verificar: campos obrigatórios, formato de email, tamanho de string
```

**Node.js:**
```javascript
app.post('/users', (req, res) => {
    const { name, email, age } = req.body
    // SINAL: sem validação antes de usar
    db.query('INSERT INTO users (name, email, age) VALUES ($1, $2, $3)',
             [name, email, age])  // age pode ser string, undefined, etc.
})
```

### Impacto
- Crashes por dados faltantes (KeyError, TypeError, undefined)
- Injeção de dados malformados no banco
- Erros 500 expostos ao usuário em vez de 400 com mensagem clara

---

## AP-06 | SQL Injection Vulnerability
**Severidade:** CRITICAL

### O que é
Dados do usuário são concatenados diretamente em strings SQL sem sanitização ou uso de prepared statements.

### Sinais de Detecção
- Concatenação de strings em queries SQL com `+`, `%s` (format), f-strings ou template literals

**Python:**
```python
# CRÍTICO — qualquer destes padrões:
query = "SELECT * FROM usuarios WHERE nome = '" + nome + "'"
query = "SELECT * FROM produtos WHERE id = %s" % produto_id  # format string
query = f"DELETE FROM pedidos WHERE id = {pedido_id}"  # f-string
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
```

**Node.js:**
```javascript
// CRÍTICO — qualquer destes padrões:
db.query("SELECT * FROM users WHERE id = " + userId)
db.query(`SELECT * FROM products WHERE name = '${productName}'`)
db.run("DELETE FROM orders WHERE id = " + orderId)
```

### Impacto
- Vulnerabilidade de segurança crítica — permite extração/destruição de dados
- Violação de LGPD e compliance
- Vetor de ataque mais comum em aplicações web

---

## AP-07 | Error Handling Ausente ou Inadequado
**Severidade:** MEDIUM

### O que é
Operações que podem falhar (queries de banco, parsing de JSON, operações de rede) sem tratamento de erro adequado, resultando em crashes ou stack traces expostos.

### Sinais de Detecção
- Operações de DB sem try/catch ou .catch()
- `request.get_json()` sem verificação de None
- Ausência de handler de erro global
- `console.error` ou `print(e)` sem retorno de erro HTTP adequado

**Python:**
```python
# SINAL: sem try/except
@app.route('/produtos/<id>')
def get_produto(id):
    produto = db.execute("SELECT * FROM produtos WHERE id = ?", (id,)).fetchone()
    return jsonify(produto)  # crash se produto for None ou query falhar

# SINAL: erro exposto
except Exception as e:
    return str(e), 500  # stack trace exposto ao cliente
```

**Node.js:**
```javascript
// SINAL: sem try/catch em async
app.get('/products/:id', async (req, res) => {
    const product = await db.query('SELECT...')  // unhandled rejection
    res.json(product.rows[0])  // crash se rows[0] for undefined
})

// SINAL: sem error middleware global
// (ausência de: app.use((err, req, res, next) => {...}))
```

### Impacto
- Crashes em produção com stack traces expostos
- Experiência do usuário degradada (erros 500 sem contexto)
- Dificuldade de debugging em produção

---

## AP-08 | Código Duplicado (DRY Violation)
**Severidade:** MEDIUM

### O que é
Blocos idênticos ou muito similares de código repetidos em múltiplos lugares, normalmente para operações de conexão com banco, validação ou formatação de resposta.

### Sinais de Detecção
- Bloco de conexão com banco repetido em múltiplas funções
- Mesmo padrão de validação copiado em vários handlers
- Função de formatação de resposta reescrita em vários lugares

**Python:**
```python
# SINAL: conexão reaberta em cada função
def get_produtos():
    conn = sqlite3.connect('database.db')  # duplicado
    cursor = conn.cursor()
    # ...

def criar_pedido():
    conn = sqlite3.connect('database.db')  # duplicado
    cursor = conn.cursor()
    # ...
```

**Node.js:**
```javascript
// SINAL: mesma lógica de resposta de erro duplicada
app.get('/users', (req, res) => {
    if (!req.headers.authorization) {
        return res.status(401).json({ error: 'Unauthorized' })  // duplicado
    }
    // ...
})
app.get('/products', (req, res) => {
    if (!req.headers.authorization) {
        return res.status(401).json({ error: 'Unauthorized' })  // duplicado
    }
    // ...
})
```

### Impacto
- Manutenção custosa — correção precisa ser feita em N lugares
- Inconsistências surgem quando apenas alguns lugares são atualizados
- Violação do princípio DRY (Don't Repeat Yourself)

---

## AP-09 | Magic Numbers e Magic Strings
**Severidade:** LOW

### O que é
Valores literais numéricos ou strings usados diretamente no código sem nomear ou documentar seu significado.

### Sinais de Detecção
- Números como `0.9`, `10`, `3600`, `24` usados em cálculos sem constante nomeada
- Strings de status, tipo ou configuração escritas literalmente em múltiplos lugares

**Python:**
```python
# SINAL: magic numbers
if quantidade > 10:           # o que significa 10?
    desconto = preco * 0.9    # por que 0.9?
    
token_expiry = 3600           # segundos? horas?

if status == 'PENDING':       # magic string repetida em vários lugares
    pass
```

**Node.js:**
```javascript
// SINAL:
if (items.length > 5) { ... }     // por que 5?
setTimeout(callback, 86400000)    // 1 dia em ms, não óbvio
if (user.role === 'admin') { ... } // string repetida sem constante
```

### Impacto
- Código difícil de entender sem contexto
- Manutenção: alterar um valor requer busca em todo o código
- Inconsistências quando o valor é usado com variações

---

## AP-10 | Nomenclatura Inconsistente ou Confusa
**Severidade:** LOW

### O que é
Variáveis, funções ou arquivos com nomes genéricos, abreviações obscuras ou inconsistência de convenções (camelCase vs snake_case misturados, por exemplo).

### Sinais de Detecção
- Variáveis com nomes como `d`, `tmp`, `data`, `obj`, `res2`, `temp`
- Funções com nomes genéricos como `process()`, `handle()`, `doStuff()`
- Mix de convenções: `getUserById` e `get_user_by_id` no mesmo projeto Python
- Arquivos como `utils.js` com responsabilidades não relacionadas

**Python:**
```python
# SINAL:
def process(d):           # o que é d? o que processa?
    tmp = d.get('x')      # o que é x?
    return tmp

def helper(data, flag):   # flag do quê?
    pass
```

### Impacto
- Curva de aprendizado aumentada para novos membros
- Erros de lógica por confusão de variáveis similares
- Revisões de código mais lentas

---

## AP-11 | Ausência de Configuração de CORS Adequada
**Severidade:** MEDIUM

### O que é
CORS configurado para aceitar qualquer origem (`*`) em APIs que não são públicas, ou ausência total de configuração CORS.

### Sinais de Detecção

**Python:**
```python
# SINAL: wildcard sem restrição
from flask_cors import CORS
CORS(app)  # aceita qualquer origem
CORS(app, origins="*")

# SINAL: ausência total de CORS (pode causar erros no frontend)
# (nenhum import de flask_cors ou decorator de CORS)
```

**Node.js:**
```javascript
// SINAL: wildcard
app.use(cors())  // aceita tudo
app.use(cors({ origin: '*' }))

// SINAL: header manual sem restrição
app.use((req, res, next) => {
    res.header('Access-Control-Allow-Origin', '*')
    next()
})
```

### Impacto
- APIs de negócio acessíveis de qualquer domínio
- Risco de ataques CSRF em APIs com autenticação baseada em cookies
- Violação de boas práticas de segurança

---

## AP-12 | API Deprecated em Uso
**Severidade:** MEDIUM

### O que é
Uso de funções, métodos ou padrões marcados como deprecated pela versão atual do framework, que podem ser removidos em versões futuras.

### Sinais de Detecção
Cruzar com a tabela de APIs deprecated do arquivo `01-project-analysis.md`.

**Flask (Python) — exemplos:**
```python
# SINAL: decorator deprecated desde Flask 2.3
@app.before_first_request
def init():
    setup_db()

# SINAL: uso de flask.ext (removido no Flask 1.0)
from flask.ext.sqlalchemy import SQLAlchemy
```

**Express (Node.js) — exemplos:**
```javascript
// SINAL: res.json com dois argumentos (deprecated Express 4)
res.json(200, { data: result })

// SINAL: req.param() (deprecated Express 4)
const id = req.param('id')

// SINAL: body-parser inline (deprecated Express 4 — use express.json())
app.use(express.bodyParser())
```

### Impacto
- Incompatibilidade com versões futuras do framework
- Warnings em logs que obscurecem erros reais
- Técnica Debt acumulada

---

## Resumo de Severidades

| ID | Anti-Pattern | Severidade |
|---|---|---|
| AP-01 | God Class / God File | CRITICAL |
| AP-02 | Hardcoded Credentials | CRITICAL |
| AP-06 | SQL Injection | CRITICAL |
| AP-03 | Lógica de Negócio em Routes | HIGH |
| AP-04 | N+1 Query Problem | HIGH |
| AP-05 | Ausência de Validação de Entrada | HIGH |
| AP-07 | Error Handling Inadequado | MEDIUM |
| AP-08 | Código Duplicado (DRY) | MEDIUM |
| AP-11 | CORS Inadequado | MEDIUM |
| AP-12 | API Deprecated | MEDIUM |
| AP-09 | Magic Numbers/Strings | LOW |
| AP-10 | Nomenclatura Confusa | LOW |
