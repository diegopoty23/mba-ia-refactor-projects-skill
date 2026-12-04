# Catálogo de Antipatterns e Code Smells

## 1. Objetivo

Este catálogo define problemas arquiteturais, de implementação, segurança, desempenho e manutenção que devem ser investigados durante a auditoria de aplicações legadas.

Os padrões são agnósticos de linguagem. Os exemplos indicam situações comuns em Python/Flask e JavaScript/Node.js/Express, mas a análise deve considerar também outras tecnologias.

A presença de um padrão deve ser confirmada por evidências no código. Não classificar um problema apenas pela aparência ou pelo nome de uma função.

## 2. Classificação de severidade

| Severidade | Critério |
|---|---|
| CRITICAL | Vulnerabilidade explorável, exposição grave de dados ou possibilidade de comprometimento significativo do sistema. |
| HIGH | Falha relevante de segurança, integridade, disponibilidade ou arquitetura com impacto elevado. |
| MEDIUM | Problema que prejudica manutenção, desempenho, testabilidade ou confiabilidade. |
| LOW | Problema localizado de legibilidade, padronização ou simplicidade. |

A severidade deve considerar contexto, exposição, possibilidade de exploração e impacto real. Um mesmo antipattern pode receber severidades diferentes dependendo do cenário.

## 3. Catálogo

### AP-01 — SQL Injection

**Severidade típica:** CRITICAL.

**Descrição:** construção de comandos SQL por concatenação ou interpolação de valores controlados pelo usuário, sem parametrização adequada.

**Como identificar:**
- Consultas SQL montadas com concatenação de strings.
- Valores de parâmetros HTTP inseridos diretamente no comando.
- Ausência de prepared statements ou parâmetros vinculados.
- Filtros dinâmicos sem validação adequada de identificadores SQL.

**Exemplos:**

Python:
```python
query = "SELECT * FROM users WHERE name = '" + name + "'"
cursor.execute(query)
```

JavaScript:
```javascript
const query = `SELECT * FROM users WHERE name = '${name}'`;
db.get(query, callback);
```

**Recomendação:**
- Utilizar parâmetros vinculados ou prepared statements.
- Utilizar recursos de parametrização do ORM.
- Validar identificadores dinâmicos por listas permitidas.
- Criar testes para entradas maliciosas.

### AP-02 — Exposição de dados sensíveis

**Severidade típica:** CRITICAL ou HIGH.

**Descrição:** informações confidenciais são retornadas em respostas, registros de log, mensagens de erro ou arquivos acessíveis indevidamente.

**Como identificar:**
- Senhas presentes em métodos de serialização.
- Tokens, chaves ou dados financeiros em respostas JSON.
- Dados completos de cartões ou credenciais em logs.
- Informações internas retornadas em endpoints de diagnóstico.
- Exceções contendo dados sensíveis.

**Recomendação:**
- Criar serializers ou DTOs com campos explicitamente permitidos.
- Nunca retornar senhas, hashes, tokens privados ou credenciais.
- Mascarar dados financeiros e pessoais nos logs.
- Restringir informações de diagnóstico.
- Aplicar controle de acesso conforme a sensibilidade dos dados.

### AP-03 — Segredos e credenciais hardcoded

**Severidade típica:** CRITICAL ou HIGH.

**Descrição:** credenciais, tokens, senhas ou chaves privadas são armazenados diretamente no código-fonte.

**Como identificar:**
- Senhas fixas em arquivos de configuração.
- Chaves de API e SMTP declaradas em constantes.
- Secret keys previsíveis.
- Credenciais padrão utilizadas em produção.
- Valores sensíveis versionados no repositório.

**Recomendação:**
- Utilizar variáveis de ambiente ou gerenciadores de segredos.
- Fornecer arquivos de exemplo sem credenciais reais.
- Rotacionar credenciais expostas.
- Validar configurações obrigatórias durante a inicialização.
- Nunca registrar valores secretos em logs.

### AP-04 — Ausência de autenticação e autorização

**Severidade típica:** CRITICAL ou HIGH.

**Descrição:** operações protegidas podem ser executadas sem verificar a identidade do usuário ou suas permissões.

**Como identificar:**
- Rotas administrativas sem proteção visível.
- Operações de exclusão ou alteração sem verificação de permissões.
- Usuário consegue alterar o próprio papel ou privilégios.
- Endpoints sensíveis acessíveis sem autenticação.
- Confusão entre autenticação e autorização.

**Recomendação:**
- Implementar autenticação apropriada à aplicação.
- Aplicar autorização por recurso, operação e papel.
- Validar permissões no servidor.
- Não confiar em campos de papel enviados pelo cliente.
- Criar testes de acesso permitido e negado.

**Atenção:** verificar também middlewares globais e mecanismos de segurança externos antes de concluir que uma rota está desprotegida.

### AP-05 — Senhas armazenadas de forma insegura

**Severidade típica:** CRITICAL ou HIGH.

**Descrição:** senhas são armazenadas em texto puro ou utilizando algoritmos inadequados para armazenamento de senhas.

**Como identificar:**
- Senhas armazenadas diretamente no banco.
- Uso de MD5, SHA-1 ou SHA-256 simples para armazenamento de senhas.
- Codificação Base64 utilizada como se fosse criptografia.
- Ausência de salt e fator de custo apropriado.

**Recomendação:**
- Utilizar algoritmos próprios para senhas, como Argon2id, bcrypt ou PBKDF2.
- Configurar parâmetros de custo adequados.
- Planejar migração segura das senhas existentes.
- Nunca retornar senha ou hash nas respostas da API.

### AP-06 — God Class / God Module

**Severidade típica:** HIGH ou MEDIUM.

**Descrição:** uma classe ou módulo concentra responsabilidades excessivas, tornando-se difícil de manter, testar e evoluir.

**Como identificar:**
- Um módulo gerencia rotas, banco, relatórios e regras de negócio.
- Classes com muitos métodos de naturezas diferentes.
- Alterações simples exigem modificações em diversas partes da mesma classe.
- Alta quantidade de dependências e responsabilidades.

**Recomendação:**
- Separar responsabilidades por domínio.
- Criar controllers, services, repositories e módulos especializados quando apropriado.
- Aplicar o princípio da responsabilidade única.
- Evitar fragmentação excessiva em classes sem propósito claro.

### AP-07 — Mistura de responsabilidades entre camadas

**Severidade típica:** HIGH ou MEDIUM.

**Descrição:** controllers, models, views e serviços executam responsabilidades que deveriam pertencer a outras camadas.

**Como identificar:**
- Controllers executam consultas SQL diretamente.
- Models gerenciam respostas HTTP.
- Regras de negócio estão espalhadas por rotas.
- Services manipulam detalhes de apresentação.
- Persistência, validação e integração externa estão fortemente acopladas.

**Recomendação:**
- Controllers devem coordenar requisições e respostas.
- Services devem concentrar regras de negócio.
- Models devem representar entidades e comportamentos de domínio ou persistência, conforme a arquitetura adotada.
- Repositories devem encapsular acesso a dados quando houver benefício real.
- Views ou serializers devem controlar a representação das respostas.

### AP-08 — Código duplicado

**Severidade típica:** MEDIUM ou LOW.

**Descrição:** regras, consultas ou transformações semelhantes são implementadas repetidamente.

**Como identificar:**
- Blocos semelhantes em diferentes controllers.
- Validações repetidas.
- Montagem de respostas com lógica duplicada.
- Regras de negócio implementadas em mais de um local.

**Recomendação:**
- Extrair funções, métodos ou serviços reutilizáveis.
- Centralizar regras de domínio.
- Compartilhar consultas e transformações.
- Evitar abstrações genéricas que aumentem a complexidade sem benefício.

### AP-09 — Consultas N+1 e acesso ineficiente ao banco

**Severidade típica:** MEDIUM ou HIGH.

**Descrição:** uma consulta inicial é seguida por consultas adicionais repetidas para cada registro retornado.

**Como identificar:**
- Consultas dentro de loops.
- Busca individual de usuário ou categoria para cada tarefa.
- Carregamento repetido de relacionamentos.
- Listagens que executam muitas consultas para montar uma resposta.

**Recomendação:**
- Utilizar joins, eager loading ou consultas agregadas.
- Revisar estratégias de carregamento de relacionamentos.
- Avaliar índices e paginação.
- Medir o número de consultas antes e depois da mudança.

### AP-10 — Tratamento inadequado de erros e transações

**Severidade típica:** HIGH ou MEDIUM.

**Descrição:** falhas são ignoradas, tratadas genericamente ou deixam operações parcialmente concluídas.

**Como identificar:**
- Blocos catch/except vazios.
- Erros ignorados em callbacks.
- Retorno de sucesso mesmo após falha de persistência.
- Operações relacionadas sem transação.
- Mensagens internas expostas diretamente ao cliente.

**Recomendação:**
- Tratar exceções específicas.
- Registrar erros com contexto, sem expor segredos.
- Utilizar transações em operações que precisam de atomicidade.
- Garantir rollback quando necessário.
- Retornar códigos HTTP e mensagens coerentes.
- Não ocultar falhas que afetam a integridade dos dados.

### AP-11 — Configuração insegura ou inadequada para produção

**Severidade típica:** HIGH ou MEDIUM.

**Descrição:** configurações de desenvolvimento ou valores previsíveis são utilizados em ambientes de produção.

**Como identificar:**
- Debug habilitado em produção.
- Segredos fixos ou previsíveis.
- CORS excessivamente permissivo.
- Endpoints administrativos sem proteção.
- Configurações de diagnóstico expondo detalhes internos.
- Configurações de ambiente espalhadas pelo código.

**Recomendação:**
- Separar configurações por ambiente.
- Desabilitar debug em produção.
- Restringir origens e métodos CORS.
- Proteger endpoints administrativos.
- Validar configurações durante a inicialização.

### AP-12 — Uso de APIs deprecated ou obsoletas

**Severidade típica:** MEDIUM ou HIGH.

**Descrição:** utilização de métodos, bibliotecas ou interfaces oficialmente depreciadas, removidas ou incompatíveis com a versão instalada.

**Como identificar:**
- Avisos de depreciação durante execução ou testes.
- Métodos documentados como deprecated na versão utilizada.
- Dependências sem suporte ou incompatíveis.
- Uso de interfaces antigas quando há substituição recomendada.
- Chamadas removidas em versões recentes.

**Exemplo:**

SQLAlchemy 2.x:
```python
user = User.query.get(user_id)
```

Alternativa recomendada no contexto de SQLAlchemy 2.x:
```python
user = db.session.get(User, user_id)
```

**Recomendação:**
- Consultar a documentação oficial da versão instalada.
- Verificar changelogs e avisos de depreciação.
- Substituir APIs obsoletas por alternativas suportadas.
- Avaliar compatibilidade com as dependências existentes.
- Executar testes após a substituição.

**Atenção:** não classificar uma API como deprecated apenas por ser antiga. Confirmar sua situação na documentação correspondente à versão utilizada.

## 4. Regras para registrar findings

Cada finding deve conter:

| Campo | Descrição |
|---|---|
| ID | Identificador único, por exemplo, P1-01. |
| Antipattern | Categoria identificada. |
| Severidade | CRITICAL, HIGH, MEDIUM ou LOW. |
| Arquivo e linhas | Localização exata da evidência. |
| Evidência | Trecho ou comportamento observado. |
| Impacto | Consequência técnica ou de negócio. |
| Recomendação | Ação proposta para corrigir o problema. |
| Confiança | Confirmado, provável ou necessita validação. |

## 5. Cuidados durante a auditoria

- Não classificar ausência de evidência como prova de ausência de segurança.
- Investigar middlewares, configurações globais e mecanismos externos.
- Não confundir preferência de estilo com defeito arquitetural.
- Não considerar toda função longa como antipattern sem avaliar suas responsabilidades.
- Não recomendar Repository ou Service para toda operação automaticamente.
- Não alterar código durante a auditoria.
- Não afirmar que uma vulnerabilidade é explorável sem evidência suficiente.
- Registrar limitações quando não houver acesso a configurações, infraestrutura ou ambiente de execução.

## 6. Resultado esperado

O catálogo deve orientar uma auditoria consistente, reproduzível e fundamentada em evidências, permitindo que a Skill identifique problemas relevantes sem depender de uma linguagem ou framework específico.