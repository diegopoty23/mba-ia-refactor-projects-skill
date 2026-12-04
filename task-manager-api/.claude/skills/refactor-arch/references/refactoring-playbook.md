# Playbook de Refatoração MVC

## 1. Objetivo

Este documento apresenta estratégias práticas para corrigir problemas arquiteturais e técnicos identificados durante a auditoria.

Cada refatoração deve:
- Ter um problema identificado como justificativa.
- Ser compatível com a stack e as versões utilizadas.
- Preservar o comportamento esperado.
- Ser incremental e verificável.
- Possuir testes ou validações correspondentes.

Os exemplos são ilustrativos e devem ser adaptados ao código real.

## 2. Padrões de refatoração

### RP-01 — Separar rotas, controllers e regras de negócio

**Problema:** endpoints concentram recebimento da requisição, validação, regras de negócio e persistência.

**Antes — Flask:**

```python
@app.route("/users", methods=["POST"])
def create_user():
    data = request.json
    user = User(data["name"], data["email"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201
```

**Depois — organização por responsabilidades:**

Controller:
```python
def create_user():
    data = request.get_json()
    user = user_service.create_user(data)
    return jsonify(user_schema.dump(user)), 201
```

Service:
```python
def create_user(data):
    user = User(name=data["name"], email=data["email"])
    return user_repository.save(user)
```

Repository:
```python
def save(user):
    db.session.add(user)
    db.session.commit()
    return user
```

**Benefício:** reduz acoplamento e facilita testes independentes.

### RP-02 — Separar inicialização da aplicação e configuração

**Problema:** configuração, registro de rotas, inicialização de banco e execução do servidor estão concentrados no mesmo arquivo.

**Antes:**

```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "secret"
db.init_app(app)
app.register_blueprint(user_routes)
app.run(debug=True)
```

**Depois — Flask Application Factory:**

```python
def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(config or DefaultConfig)

    db.init_app(app)
    app.register_blueprint(user_routes)

    return app
```

Ponto de entrada:

```python
app = create_app()

if __name__ == "__main__":
    app.run()
```

**Benefício:** facilita testes, configuração por ambiente e inicialização controlada.

**Atenção:** não executar `app.run()` durante importação do módulo.

### RP-03 — Encapsular acesso ao banco de dados

**Problema:** controllers ou services executam consultas diretamente e repetem comandos de persistência.

**Antes:**

```python
@app.route("/users/<int:user_id>")
def get_user(user_id):
    user = User.query.filter_by(id=user_id).first()
    return jsonify(user.to_dict())
```

**Depois:**

Repository:
```python
def find_by_id(user_id):
    return db.session.get(User, user_id)
```

Service:
```python
def get_user(user_id):
    user = user_repository.find_by_id(user_id)

    if user is None:
        raise UserNotFoundError()

    return user
```

Controller:
```python
def get_user(user_id):
    user = user_service.get_user(user_id)
    return jsonify(user_schema.dump(user))
```

**Benefício:** centraliza persistência e permite testar regras sem depender diretamente do banco.

**Atenção:** criar Repository quando houver benefício real. Para operações simples, não introduzir abstração desnecessária.

### RP-04 — Remover duplicação de regras de negócio

**Problema:** a mesma validação ou transformação aparece em diferentes endpoints.

**Antes:**

```python
if task.status not in ["pending", "done", "cancelled"]:
    return {"error": "Invalid status"}, 400
```

O mesmo trecho é repetido em vários controllers.

**Depois:**

```python
VALID_STATUSES = {"pending", "done", "cancelled"}

def validate_status(status):
    if status not in VALID_STATUSES:
        raise InvalidStatusError(status)
```

Os pontos de entrada reutilizam a mesma regra.

**Benefício:** evita divergências e facilita mudanças futuras.

### RP-05 — Parametrizar consultas SQL

**Problema:** valores de entrada são concatenados diretamente em comandos SQL.

**Antes:**

```python
query = f"SELECT * FROM users WHERE email = '{email}'"
cursor.execute(query)
```

**Depois:**

```python
query = "SELECT * FROM users WHERE email = ?"
cursor.execute(query, (email,))
```

Em Node.js, utilizar os parâmetros vinculados oferecidos pelo driver ou ORM.

**Benefício:** reduz o risco de SQL Injection.

**Atenção:** parâmetros SQL protegem valores. Identificadores dinâmicos, como nomes de colunas e tabelas, precisam de validação por lista permitida.

### RP-06 — Proteger dados de saída com serializers ou DTOs

**Problema:** entidades são convertidas diretamente em JSON e expõem campos internos.

**Antes:**

```python
def to_dict(self):
    return {
        "id": self.id,
        "email": self.email,
        "password": self.password
    }
```

**Depois:**

```python
def to_public_dict(self):
    return {
        "id": self.id,
        "email": self.email
    }
```

Preferencialmente, utilizar um schema ou serializer específico para a resposta pública.

**Benefício:** controla a exposição de dados e desacopla persistência da representação externa.

### RP-07 — Centralizar tratamento de erros

**Problema:** cada endpoint implementa tratamento de exceções diferente ou ignora falhas.

**Antes:**

```javascript
app.get("/users", (req, res) => {
  db.all("SELECT * FROM users", (err, rows) => {
    if (err) return res.json([]);
    res.json(rows);
  });
});
```

**Depois:**

```javascript
app.get("/users", async (req, res, next) => {
  try {
    const users = await userService.listUsers();
    res.json(users);
  } catch (error) {
    next(error);
  }
});
```

Middleware centralizado:

```javascript
function errorHandler(err, req, res, next) {
  console.error(err);

  res.status(err.statusCode || 500).json({
    error: "Internal server error"
  });
}
```

**Benefício:** padroniza respostas e evita ocultar falhas relevantes.

**Atenção:** adequar a implementação à versão do Express e ao mecanismo de execução assíncrona utilizado.

### RP-08 — Otimizar consultas N+1

**Problema:** consultas adicionais são executadas repetidamente dentro de loops.

**Antes:**

```python
tasks = Task.query.all()

for task in tasks:
    user = User.query.get(task.user_id)
    print(user.name)
```

**Depois — SQLAlchemy:**

```python
tasks = (
    Task.query
    .options(joinedload(Task.user))
    .all()
)

for task in tasks:
    print(task.user.name)
```

**Benefício:** reduz a quantidade de consultas ao banco.

**Atenção:** escolher joinedload, selectinload, joins ou agregações conforme os relacionamentos e o volume de dados. Medir antes e depois.

### RP-09 — Utilizar transações para operações relacionadas

**Problema:** operações compostas podem deixar dados parcialmente gravados.

**Antes:**

```python
db.session.add(order)
db.session.commit()

db.session.add(payment)
db.session.commit()
```

**Depois:**

```python
try:
    db.session.add(order)
    db.session.add(payment)
    db.session.commit()
except Exception:
    db.session.rollback()
    raise
```

**Benefício:** preserva a atomicidade de operações que precisam ser concluídas em conjunto.

**Atenção:** verificar limites transacionais e efeitos externos. Chamadas a serviços externos não são automaticamente revertidas por rollback do banco.

### RP-10 — Remover credenciais hardcoded

**Problema:** segredos estão diretamente no código-fonte.

**Antes:**

```python
SMTP_PASSWORD = "senha123"
```

**Depois:**

```python
import os

SMTP_PASSWORD = os.environ["SMTP_PASSWORD"]
```

Arquivo de exemplo:

```text
SMTP_PASSWORD=change-me
```

**Benefício:** evita versionamento de credenciais e permite configuração por ambiente.

**Atenção:** arquivos de exemplo nunca devem conter segredos reais. Credenciais já expostas devem ser rotacionadas.

### RP-11 — Substituir APIs deprecated

**Problema:** chamadas antigas podem gerar avisos ou deixar de funcionar em versões futuras.

**Antes — SQLAlchemy 2.x:**

```python
user = User.query.get(user_id)
```

**Depois:**

```python
user = db.session.get(User, user_id)
```

**Benefício:** utiliza a interface recomendada no SQLAlchemy 2.x.

**Atenção:** confirmar a depreciação na documentação da versão instalada antes de substituir qualquer API. Avaliar compatibilidade e executar testes de regressão.

### RP-12 — Separar configuração do servidor e da aplicação Express

**Problema:** o módulo da aplicação também inicia o servidor, dificultando testes e reutilização.

**Antes:**

```javascript
const express = require("express");
const app = express();

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

app.listen(3000);
```

**Depois — app.js:**

```javascript
const express = require("express");

const app = express();

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

module.exports = app;
```

**server.js:**

```javascript
const app = require("./app");

const port = process.env.PORT || 3000;

app.listen(port, () => {
  console.log(`Server running on port ${port}`);
});
```

**Benefício:** permite importar a aplicação em testes sem iniciar automaticamente o servidor.

## 3. Estratégia de aplicação

Para cada finding aprovado:

1. Identificar o comportamento atual.
2. Localizar todos os pontos afetados.
3. Definir a menor alteração capaz de resolver o problema.
4. Escolher o padrão de refatoração aplicável.
5. Verificar dependências e compatibilidade.
6. Implementar a mudança.
7. Executar testes direcionados.
8. Executar testes de regressão.
9. Registrar o resultado.

## 4. Regras de preservação

Durante a refatoração:

- Preservar nomes e contratos de endpoints quando possível.
- Preservar formatos de entrada e saída.
- Preservar códigos HTTP e regras funcionais, exceto quando a correção aprovada exigir alteração.
- Preservar relacionamentos e integridade dos dados.
- Evitar alterações não relacionadas ao finding.
- Não apagar testes existentes sem justificativa.
- Não substituir bibliotecas sem avaliar impacto.
- Registrar qualquer incompatibilidade encontrada.

## 5. Critérios de conclusão

Uma refatoração pode ser considerada concluída quando:

- O problema original foi corrigido.
- As responsabilidades estão melhor separadas.
- Os testes relevantes foram executados.
- O comportamento esperado foi preservado.
- Os endpoints afetados foram validados.
- Não foram introduzidas regressões conhecidas.
- Limitações e pendências foram documentadas.