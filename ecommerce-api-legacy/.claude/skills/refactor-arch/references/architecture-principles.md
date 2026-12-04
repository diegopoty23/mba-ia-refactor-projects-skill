# Princípios Arquiteturais para Refatoração MVC

## 1. Objetivo

Estabelecer princípios para orientar a análise e a refatoração de aplicações legadas para uma arquitetura organizada por responsabilidades.

A arquitetura proposta deve ser compatível com a stack existente, respeitar as características do sistema e evitar complexidade desnecessária.

MVC não significa apenas separar arquivos em diretórios. Cada componente deve possuir responsabilidades claras e dependências coerentes.

## 2. Princípios fundamentais

### 2.1 Separação de responsabilidades

Cada módulo deve possuir uma responsabilidade principal.

- Controllers: recebem e coordenam requisições.
- Models: representam entidades e regras relacionadas ao domínio ou persistência.
- Views: representam a saída apresentada ao consumidor.
- Services: implementam casos de uso e regras de negócio.
- Repositories: encapsulam operações de persistência quando necessário.

Evitar que uma camada concentre responsabilidades de outras.

### 2.2 Responsabilidade única

Um módulo deve ter motivos bem definidos para mudar.

Identificar classes ou funções que acumulam:
- Regras de negócio.
- Acesso a banco de dados.
- Comunicação HTTP.
- Integrações externas.
- Formatação de respostas.
- Configuração da aplicação.

Separar responsabilidades quando isso reduzir acoplamento e facilitar testes.

### 2.3 Baixo acoplamento

Os módulos devem depender de contratos claros e evitar dependências desnecessárias entre camadas.

Exemplos:
- Controllers não devem conhecer detalhes de SQL.
- Services não devem depender de objetos específicos do framework HTTP sem necessidade.
- Repositories não devem construir respostas HTTP.
- Models não devem depender de controllers.

### 2.4 Alta coesão

Elementos que participam da mesma responsabilidade devem permanecer próximos.

Organizar módulos por domínio ou funcionalidade quando isso facilitar a compreensão e evolução do sistema.

### 2.5 Simplicidade e evolução incremental

A refatoração deve priorizar mudanças pequenas, verificáveis e reversíveis.

- Não criar abstrações sem necessidade.
- Não introduzir frameworks apenas por preferência.
- Não reescrever todo o sistema quando uma reorganização incremental for suficiente.
- Preservar interfaces e contratos existentes sempre que possível.

## 3. Responsabilidades das camadas

### 3.1 Model

Responsabilidades:
- Representar entidades e seus atributos.
- Definir relacionamentos entre entidades.
- Manter regras e invariantes próprias do domínio quando apropriado.
- Representar a persistência conforme a tecnologia utilizada.

Evitar:
- Gerenciar requisições HTTP.
- Retornar respostas HTTP.
- Controlar navegação ou apresentação.
- Concentrar regras de aplicação que envolvem múltiplos componentes.

### 3.2 View

Responsabilidades:
- Representar os dados de saída.
- Controlar a apresentação ou serialização das informações.
- Aplicar formatos de resposta adequados ao consumidor.

Em APIs REST, a View pode ser implementada por:
- Serializers.
- Schemas.
- DTOs.
- Formatadores de resposta.

Evitar:
- Consultar diretamente o banco de dados.
- Executar regras de negócio.
- Manipular autenticação ou autorização.

### 3.3 Controller

Responsabilidades:
- Receber requisições.
- Validar aspectos básicos da entrada.
- Acionar os casos de uso ou serviços apropriados.
- Converter resultados em respostas.
- Encaminhar erros para o tratamento adequado.

Evitar:
- Concentrar regras de negócio.
- Executar consultas SQL diretamente.
- Implementar integrações externas complexas.
- Duplicar lógica entre endpoints.

### 3.4 Service

Responsabilidades:
- Implementar casos de uso.
- Coordenar operações de negócio.
- Aplicar regras de domínio que envolvem múltiplos componentes.
- Coordenar transações quando necessário.
- Orquestrar integrações externas.

Evitar:
- Conhecer detalhes de apresentação HTTP.
- Retornar objetos de resposta específicos do framework sem necessidade.
- Repetir regras já centralizadas em outros componentes.

### 3.5 Repository / DAO

Responsabilidades:
- Encapsular operações de leitura e gravação.
- Centralizar consultas complexas.
- Abstrair detalhes de persistência quando isso trouxer benefício.
- Facilitar testes e evolução do acesso aos dados.

Evitar:
- Implementar regras de negócio.
- Conhecer detalhes de requisições HTTP.
- Criar uma camada genérica sem necessidade real.

## 4. Organização de referência por tecnologia

As estruturas abaixo são exemplos. A Skill deve adaptá-las à arquitetura identificada.

### 4.1 Python com Flask

Uma organização possível:

```text
project/
├── app.py
├── config.py
├── database.py
├── models/
│   ├── __init__.py
│   └── user.py
├── controllers/
│   ├── __init__.py
│   └── user_controller.py
├── services/
│   └── user_service.py
├── repositories/
│   └── user_repository.py
├── schemas/
│   └── user_schema.py
├── routes/
│   └── user_routes.py
└── tests/
```

Orientações:
- Utilizar Blueprints para organizar rotas quando apropriado.
- Manter a criação da aplicação em uma factory, se isso melhorar inicialização e testes.
- Separar configuração por ambiente.
- Evitar importações circulares.
- Manter o contexto da aplicação e do banco sob controle.

### 4.2 JavaScript com Node.js e Express

Uma organização possível:

```text
project/
├── src/
│   ├── app.js
│   ├── server.js
│   ├── config/
│   │   └── database.js
│   ├── models/
│   │   └── user.model.js
│   ├── controllers/
│   │   └── user.controller.js
│   ├── services/
│   │   └── user.service.js
│   ├── repositories/
│   │   └── user.repository.js
│   ├── routes/
│   │   └── user.routes.js
│   ├── middlewares/
│   └── views/
│       └── user.serializer.js
└── tests/
```

Orientações:
- Separar configuração do Express e inicialização do servidor.
- Utilizar routers para organizar endpoints.
- Centralizar tratamento de erros quando apropriado.
- Evitar callbacks profundamente aninhados.
- Utilizar async/await de forma consistente, respeitando a versão do Node.js.
- Não introduzir camadas sem necessidade.

## 5. Fluxo esperado de uma requisição

Em uma API organizada:

1. A rota identifica o endpoint e encaminha a requisição.
2. Middlewares executam verificações transversais, como autenticação.
3. O controller recebe os dados e coordena a operação.
4. O service executa as regras de negócio.
5. O repository realiza operações de persistência quando necessário.
6. O model representa as entidades envolvidas.
7. O resultado retorna ao controller.
8. A View ou serializer prepara a resposta.
9. O controller devolve a resposta ao cliente.

Fluxo conceitual:

```text
Cliente
   |
   v
Rota / Middleware
   |
   v
Controller
   |
   v
Service
   |
   v
Repository
   |
   v
Model / Banco de Dados
   |
   v
Service
   |
   v
View / Serializer
   |
   v
Resposta HTTP
```

O fluxo pode ser simplificado quando a operação não exigir todas as camadas.

## 6. Segurança como responsabilidade transversal

A arquitetura deve permitir a aplicação consistente de controles de segurança.

Verificar:
- Autenticação.
- Autorização.
- Validação de entrada.
- Proteção contra SQL Injection.
- Armazenamento seguro de senhas.
- Proteção de segredos.
- Tratamento de erros.
- Controle de exposição de dados.
- Logs sem informações confidenciais.

Não concentrar toda a segurança em uma única camada. Cada componente deve respeitar suas responsabilidades.

## 7. Persistência e integridade

A refatoração deve preservar a integridade dos dados.

Verificar:
- Transações.
- Chaves estrangeiras.
- Relacionamentos.
- Restrições de unicidade.
- Tratamento de concorrência.
- Ciclo de vida das conexões.
- Estratégias de carregamento de relacionamentos.
- Compatibilidade com o banco existente.

Não alterar schemas ou descartar dados sem autorização explícita.

## 8. Testabilidade

A arquitetura deve facilitar testes unitários e de integração.

Priorizar:
- Services testáveis independentemente do HTTP.
- Repositories com operações bem definidas.
- Controllers com pouca lógica.
- Dependências configuráveis.
- Isolamento de banco de dados nos testes.
- Testes de contratos dos endpoints.

Não criar abstrações exclusivamente para testes se elas aumentarem desnecessariamente a complexidade.

## 9. Compatibilidade e APIs deprecated

Durante a análise:
- Identificar versões das bibliotecas.
- Verificar avisos de depreciação.
- Consultar documentação oficial da versão utilizada.
- Identificar métodos removidos ou incompatíveis.
- Propor substituições seguras.

Durante a refatoração:
- Atualizar apenas APIs cuja substituição seja necessária ou aprovada.
- Avaliar impacto sobre dependências e contratos.
- Executar testes de regressão após mudanças.

## 10. Critérios para considerar uma arquitetura MVC adequada

A arquitetura proposta deve:

1. Separar adequadamente as responsabilidades.
2. Reduzir acoplamento desnecessário.
3. Evitar duplicação de regras.
4. Facilitar testes.
5. Preservar os contratos funcionais.
6. Respeitar a stack existente.
7. Permitir evolução incremental.
8. Evitar camadas artificiais.
9. Manter segurança e integridade.
10. Possuir organização compreensível para outros desenvolvedores.

## 11. Diretriz final

A melhor arquitetura não é necessariamente a que possui mais diretórios ou classes.

A Skill deve propor a menor reorganização que resolva os problemas identificados, preserve o comportamento esperado e melhore a manutenção do sistema.