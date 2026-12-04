# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

## Análise Manual

Esta análise foi realizada sobre o código-fonte antes da refatoração. Ela é uma auditoria estática: os riscos abaixo foram comprovados pelo código ou classificados como dependentes de validação dinâmica quando não havia execução disponível na fase inicial.

### Projeto 1 — `code-smells-project`

Foram registrados 11 findings: 3 CRITICAL, 3 HIGH, 3 MEDIUM e 2 LOW.

| ID | Severidade | Problema identificado | Justificativa |
|---|---|---|---|
| P1-01 | CRITICAL | Execução arbitrária de SQL em `/admin/query` | `app.py:59-76` passa SQL fornecido pelo cliente diretamente ao cursor, permitindo alteração ou consulta não autorizada de dados. |
| P1-02 | CRITICAL | Senhas persistidas e comparadas em texto puro | `database.py:27-31`, `database.py:74-84` e `models.py:109-129` permitem comprometimento imediato das contas se o banco ou backup forem obtidos. |
| P1-03 | CRITICAL | Segredos e credenciais fixos no código | `app.py:7-8`, `database.py:73-78` e `controllers.py:264-290` usam chave, credenciais iniciais e informação de configuração previsíveis ou expostas. |
| P1-04 | HIGH | SQL construído por concatenação/interpolação | `models.py:28-299` contém várias consultas vulneráveis a SQL Injection em busca, login, produtos e pedidos. |
| P1-05 | HIGH | Endpoints administrativos sem autenticação/autorização demonstrável | Reset e execução SQL em `app.py:47-76` não possuem proteção visível no repositório. |
| P1-06 | HIGH | Operações de pedido não são transacionais | `models.py:133-169` grava pedido, itens e estoque sem bloco explícito de transação e rollback. |
| P1-07 | MEDIUM | Consultas N+1 e lógica duplicada de pedidos | `models.py:171-233` consulta itens e produtos dentro de iterações e repete a montagem de pedidos. |
| P1-08 | MEDIUM | Mistura de responsabilidades em módulos monolíticos | `app.py`, `controllers.py` e `models.py` concentram configuração, HTTP, regras, SQL e serialização. |
| P1-09 | MEDIUM | Tratamento de erros não padronizado | Capturas de `Exception`, exposição de detalhes e ausência de handler central podem revelar informações internas. |
| P1-10 | LOW | Validações de produtos duplicadas | `controllers.py:24-94` repete preço, estoque e campos obrigatórios na criação e atualização. |
| P1-11 | LOW | Imports não utilizados | `database.py:2` e `models.py:2` importam símbolos sem uso observado. |

### Projeto 2 — `ecommerce-api-legacy`

Foram registrados 12 findings: 0 CRITICAL, 4 HIGH, 6 MEDIUM e 2 LOW.

| ID | Severidade | Problema identificado | Justificativa |
|---|---|---|---|
| P2-01 | HIGH | Transformação de senha fraca e previsível | `src/utils.js:17-23` usa Base64 e repetição de caracteres em vez de derivação segura com salt e custo. |
| P2-02 | HIGH | Segredos e credenciais literais | `src/utils.js:1-7` fixa valores de banco, gateway e SMTP no código. |
| P2-03 | HIGH | Dados de cartão e chave do gateway em logs | `src/AppManager.js:33-46` registra PAN e segredo em texto, sem mascaramento. |
| P2-04 | HIGH | Endpoints sensíveis sem proteção local visível | Relatório financeiro e exclusão de usuários não verificam identidade ou papel nos arquivos analisados. |
| P2-05 | MEDIUM | Checkout não usa transação explícita | `src/AppManager.js:48-63` pode deixar matrícula, pagamento ou auditoria parcialmente gravados. |
| P2-06 | MEDIUM | Consultas N+1 no relatório financeiro | `src/AppManager.js:83-127` faz consultas separadas para matrículas, usuários e pagamentos. |
| P2-07 | MEDIUM | Integridade referencial não declarada e órfãos possíveis | IDs de matrícula/pagamento não são chaves estrangeiras e a exclusão remove só o usuário. |
| P2-08 | MEDIUM | Resposta de sucesso mesmo após falha de SQL | O callback de exclusão ignora `err` e não verifica linhas afetadas. |
| P2-09 | MEDIUM | `AppManager` concentra inicialização, HTTP, regras e SQL | O módulo acopla Express, SQLite, schema, seed, casos de uso e respostas em uma única classe. |
| P2-10 | MEDIUM | Dependências transitivas deprecated/não suportadas | O lockfile identifica pacotes de manutenção obsoletos na cadeia de instalação do projeto. |
| P2-11 | LOW | Configuração e exports sem uso observado | Campos de banco/SMTP e `totalRevenue` não tinham consumidores identificados no escopo. |
| P2-12 | LOW | Cache global write-only sem expiração ou limite | `last_checkout_*` é escrito sem leitura, retenção ou limite observados. |

### Projeto 3 — `task-manager-api`

Foram registrados 11 findings: 0 CRITICAL, 4 HIGH, 5 MEDIUM e 2 LOW.

| ID | Severidade | Problema identificado | Justificativa |
|---|---|---|---|
| P3-01 | HIGH | Senhas com MD5 simples | `models/user.py:27-32` usa hash rápido, sem salt ou fator de custo. |
| P3-02 | HIGH | Hash de senha incluído nas respostas | `User.to_dict()` e diversos endpoints serializam a propriedade `password`. |
| P3-03 | HIGH | Autenticação frágil e autorização não demonstrada | Login retorna token previsível, rotas não verificam identidade/papel e `role` pode ser enviado pelo cliente. |
| P3-04 | HIGH | Secret key fixa, debug habilitado e servidor exposto | `app.py:11-34` usa configuração insegura para execução e desenvolvimento. |
| P3-05 | MEDIUM | ORM legada e `datetime.utcnow()` deprecated | `Model.query`, `Query.get()` e timestamps legados podem exigir migração conforme versões efetivas. |
| P3-06 | MEDIUM | Consultas N+1 e materialização integral | Tasks são listadas com buscas adicionais de usuário/categoria e relatórios percorrem coleções com consultas extras. |
| P3-07 | MEDIUM | Rotas misturam validação, ORM, regras e serialização | A maior parte dos Blueprints coordena diretamente persistência e apresentação. |
| P3-08 | MEDIUM | Entrada inválida pode causar erro 500 | Conversões diretas de prioridade/ID e tratamento inadequado de JSON não normalizam erros de validação. |
| P3-09 | LOW | Imports e utilitários sem uso observado | Imports e funções auxiliares aparente ou efetivamente não referenciadas aumentam ruído de manutenção. |
| P3-10 | LOW | Regra de atraso e serialização duplicadas | Cálculos e representação de tarefas se repetem em modelos e rotas. |
| P3-11 | MEDIUM | Credenciais SMTP literais no serviço | `services/notification_service.py:7-10` fixa configuração sensível no código. |

## Construção da Skill

### Organização

A Skill foi criada em [`.claude/skills/refactor-arch/SKILL.md`](./.claude/skills/refactor-arch/SKILL.md) e segue três fases sequenciais:

1. **Fase 1 — Análise:** identificação da stack, arquitetura, ponto de entrada, fluxo, banco e estrutura; nenhuma alteração é feita.
2. **Fase 2 — Auditoria:** aplicação do checklist e do catálogo de antipatterns, findings com severidade, arquivo, linhas, impacto e recomendação, seguidos de relatório e gate de aprovação.
3. **Fase 3 — Refatoração:** reorganização MVC, preservação de contratos, correções aprovadas e validação com testes, inicialização e endpoints.

O SKILL.md estabelece restrições explícitas: não presumir arquitetura, registrar evidências concretas, diferenciar risco confirmado de necessidade de validação, não inventar testes e aguardar aprovação antes da refatoração.

### Arquivos de referência

A pasta [`.claude/skills/refactor-arch/references/`](./.claude/skills/refactor-arch/references) contém:

- [architecture-principles.md](./.claude/skills/refactor-arch/references/architecture-principles.md): responsabilidades de Model, View/serializer, Controller, Service e Repository, com exemplos Flask e Express.
- [antipattern-catalog.md](./.claude/skills/refactor-arch/references/antipattern-catalog.md): catálogo AP-01 a AP-12, sinais de detecção, severidade e cuidados de evidência.
- [audit-checklist.md](./.claude/skills/refactor-arch/references/audit-checklist.md): roteiro para stack, arquitetura, segurança, persistência, desempenho, manutenção e registro do relatório.
- [refactoring-playbook.md](./.claude/skills/refactor-arch/references/refactoring-playbook.md): 12 padrões de transformação com exemplos antes/depois, incluindo consultas parametrizadas, transações, serializers, erros, N+1, credenciais e APIs deprecated.
- [validation-strategy.md](./.claude/skills/refactor-arch/references/validation-strategy.md): checklist de dependências, estrutura MVC, testes, inicialização, endpoints, segurança e regressão.

### Catálogo e playbook

O catálogo cobre segurança, arquitetura, manutenção, persistência, desempenho e obsolescência. A distribuição foi definida por impacto comprovado, não apenas por quantidade. O playbook usa transformações incrementais: separar rotas/controllers/services/repositories, encapsular SQL, parametrizar consultas, centralizar erros, criar serializers, remover segredos, migrar APIs legadas e validar contratos.

### Agnosticismo tecnológico

A Skill não usa uma estrutura fixa para todas as stacks. Ela identifica a tecnologia na Fase 1 e adapta a organização MVC às convenções existentes:

- Flask: Blueprints ou modules de rotas, controllers, services, repositories, models, schemas/config.
- Express: módulos de routes, controllers, services, repositories, models, views/serializers e inicialização separada.
- Outros projetos: preserve a stack efetiva e use MVC conceitual; não introduza framework ou dependência sem justificativa.

### Dificuldades e decisões

As principais dificuldades foram distinguir confirmação estática de exploração dinâmica, lidar com projetos já parcialmente organizados e evitar mudanças funcionais não aprovadas. A Skill resolveu isso separando evidências por confiança, definindo limitações explícitas e mantendo o gate após a Fase 2. Outra dificuldade foi portar padrões Node/Express e Flask sem impor diretórios artificiais; a organização foi adaptada ao framework e ao fluxo existente.

## Resultados

### Resumo dos findings

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---:|---:|---:|---:|---:|
| Projeto 1 — `code-smells-project` | Python/Flask | 3 | 3 | 3 | 2 | 11 |
| Projeto 2 — `ecommerce-api-legacy` | Node.js/Express | 0 | 4 | 6 | 2 | 12 |
| Projeto 3 — `task-manager-api` | Python/Flask | 0 | 4 | 5 | 2 | 11 |

Os relatórios gerados estão em:

- [`reports/audit-project-1.md`](./reports/audit-project-1.md)
- [`reports/audit-project-2.md`](./reports/audit-project-2.md)
- [`reports/audit-project-3.md`](./reports/audit-project-3.md)

As cópias da Skill estão em:

- [`.claude/skills/refactor-arch/`](./.claude/skills/refactor-arch/)
- [`code-smells-project/.claude/skills/refactor-arch/`](./code-smells-project/.claude/skills/refactor-arch/)
- [`ecommerce-api-legacy/.claude/skills/refactor-arch/`](./ecommerce-api-legacy/.claude/skills/refactor-arch/)
- [`task-manager-api/.claude/skills/refactor-arch/`](./task-manager-api/.claude/skills/refactor-arch/)

### Comparação antes/depois

#### Projeto 1 — `code-smells-project`

- Antes: arquivos planos `app.py`, `controllers.py`, `models.py` e `database.py`, com configuração, SQL, regras HTTP, domínio e persistência misturados.
- Depois: o projeto passou a ter `config.py`, `routes.py`, `controllers.py`, `services.py`, `repositories.py`, `models.py`, `schemas.py`, `database.py` e `tests.py`, além do ponto de entrada `app.py`.
- Resultado: 11 findings revisados na refatoração; os 11 tiveram correção completa ou parcial documentada no relatório.

#### Projeto 2 — `ecommerce-api-legacy`

- Antes: `src/app.js` e `src/AppManager.js` concentravam inicialização, schema, seeds, HTTP, SQL e regras; `src/utils.js` continha configuração e utilitários.
- Depois: `src/app.js`, `src/server.js`, `src/config.js`, `src/database.js`, rotas, controllers, services, repositories, models, serializers, middleware e `test/api.test.js` definem camadas separadas.
- Resultado: os 12 findings foram registrados como corrigidos ou tratados no relatório.

#### Projeto 3 — `task-manager-api`

- Antes: já havia `models/`, `routes/`, `services/` e `utils/`, mas handlers de Blueprints concentravam validação, ORM, regra de domínio e serialização.
- Depois: a estrutura passou a incluir `config.py`, `auth.py`, `schemas.py`, controllers e repositories, com services ampliados e rotas mais focadas em HTTP.
- Resultado: os 11 findings foram documentados como corrigidos ou parcialmente mitigados; os endpoints e a estrutura MVC foram validados.

### Checklist de validação preenchido

#### Projeto 1 — `code-smells-project`

- [x] Linguagem detectada: Python.
- [x] Framework detectado: Flask 3.1.1.
- [x] Domínio descrito: API de E-commerce.
- [x] Número de arquivos analisado registrado no relatório.
- [x] Relatório segue a estrutura de identificação, resumo, findings, MVC, plano e limitações.
- [x] Cada finding possui arquivo/linhas, evidência, impacto e recomendação.
- [x] Findings classificados por severidade.
- [x] Mínimo de 5 findings excedido: 11.
- [x] APIs deprecated verificadas; nenhuma encontrada como confirmação estatística.
- [x] Auditoria registrada antes da modificação e gate de aprovação descrito.
- [x] Estrutura MVC criada.
- [x] Configuração extraída para módulo próprio.
- [x] Models e repositórios isolam dados.
- [x] Rotas separadas de controllers.
- [x] Controllers delegam regras a services.
- [x] Error handler centralizado.
- [x] Entry point claro.
- [x] Aplicação inicia sem erros.
- [x] Endpoints principais respondem conforme os testes do relatório.

#### Projeto 2 — `ecommerce-api-legacy`

- [x] Linguagem detectada: JavaScript/Node.js.
- [x] Framework detectado: Express.
- [x] Domínio descrito: LMS API com checkout.
- [x] Estrutura e ponto de entrada analisados.
- [x] Relatório padronizado com arquivos, linhas, evidências e plano.
- [x] 12 findings registrados.
- [x] Dependências deprecated registradas no lockfile; não foram declaradas APIs deprecated no código Express/sqlite3 sem evidência.
- [x] Gate de aprovação documentado antes da Fase 3.
- [x] Estrutura MVC criada em `routes`, `controllers`, `services`, `repositories`, `models`, `views` e inicialização separada.
- [x] Configuração em `src/config.js`.
- [x] Persistência isolada.
- [x] Middleware de autenticação e erro centralizado.
- [x] Entry point separado.
- [x] Inicialização executada.
- [x] Endpoints principais testados.

#### Projeto 3 — `task-manager-api`

- [x] Linguagem detectada: Python.
- [x] Framework detectado: Flask.
- [x] Domínio descrito: Task Manager.
- [x] Estrutura parcialmente organizada analisada.
- [x] Relatório padronizado com 11 findings.
- [x] Cada finding possui evidência localizada.
- [x] APIs `Model.query`/`Query.get()` e `datetime.utcnow()` registradas como legadas/condicionais.
- [x] Gate de aprovação documentado antes da Fase 3.
- [x] Estrutura MVC ampliada com routes, controllers, services, repositories, models e schemas.
- [x] Configuração extraída para `config.py`.
- [x] Persistência isolada em repositories.
- [x] Autenticação/autorização implementada.
- [x] Entry point com Application Factory.
- [x] Aplicação iniciada.
- [x] Endpoints principais e mutações sem autenticação validados.

### Resultados reais de testes e execução

> Estes resultados vêm dos relatórios documentados. Não há screenshots inventados: no material disponível não foram incluídas capturas de tela. A evidência disponível consiste nos logs textuais e nos resultados registrados abaixo.

#### Projeto 1

- `python -m compileall -q .`: aprovado.
- `python tests.py`: 8 testes executados e aprovados.
- Inicialização com `python app.py`: aprovada; debug desabilitado por padrão.
- HTTP: `GET /health` 200 sem `secret_key`; `GET /produtos` 200 com 10 produtos; `POST /login` 200 com usuário seed; reset administrativo sem token 401.
- Testes com banco temporário aprovaram CRUD, busca, login, pedidos, estoque, proteção administrativa e prevenção de SQL arbitrário.
- Limitações registradas: não houve carga, WSGI/proxy externo ou autenticação completa para todas as operações além dos endpoints administrativos.

#### Projeto 2

- `npm ci`: concluído com 119 pacotes; permaneceu um aviso de depreciação para `prebuild-install@7.1.3`.
- `npm test`: 6 testes aprovados, 0 falhas.
- A sintaxe JavaScript foi validada em 23 arquivos.
- Inicialização com `node src/app.js`: aprovada com `PORT=3001` e `ADMIN_API_TOKEN` definidos no ambiente. A porta 3001 foi utilizada porque a porta 3000 estava ocupada.
- Servidor: relatório financeiro com token retornou 200 e 2 cursos; sem token retornou 401; DELETE do usuário vinculado retornou 409.
- Checkout: sucesso 200; curso inexistente 404; pagamento recusado 400; entrada inválida 400; falha de pagamento 500 com rollback.
- Integridade: `PRAGMA foreign_key_check` sem violações.
- Logs: testes não encontraram PAN nem token administrativo.
- `npm audit --omit=dev`: 0 vulnerabilidades.
- Runtime validado: Node.js 24.14.0.
- Limitação registrada: o gateway continua simulado e o aviso remanescente do pacote de instalação não foi considerado vulnerabilidade pelo audit.

#### Projeto 3

- `python -m pip install -r requirements.txt`: dependências do projeto instaladas; foi registrada uma incompatibilidade transitiva secundária com `langchain-community` no ambiente global, fora deste projeto.
- `python -m compileall -q .`: aprovado.
- `python -m unittest -v test_app.py`: 11 testes aprovados em 1 execução.
- `python seed.py`: preservou 3 usuários, 4 categorias e 10 tasks de demonstração.
- Inicialização com `python app.py` e `SECRET_KEY`: aprovada em `127.0.0.1:5000`.
- HTTP: `/health=200`, login seed=200, 3 usuários e 10 tasks encontrados; mutações sem autenticação=401; prioridade inválida em busca=400.
- Contrato público: nenhuma propriedade `password` encontrada em `/users`.
- Limitação registrada: não houve scan de CVEs, medição quantitativa antes/depois e teste SMTP real.

### Uso da ferramenta

A execução deste desafio foi realizada com o **GitHub Copilot Agent no VS Code**. Isso é diferente das ferramentas nomeadas no enunciado como aceitas: Claude Code, Gemini CLI e OpenAI Codex. Não foi afirmado que o Copilot seja uma das opções aceitas pelo enunciado; o uso real foi registrado aqui pela necessidade de transparência.

### Observação sobre validação estática e executada

A fase inicial dos três projetos foi baseada em inspeção estática. Já os resultados desta seção são validações executadas documentadas nos relatórios: compilação, testes, inicialização e chamadas HTTP. Riscos cujas explorações ou integrações não foram realizadas permanecem explicitamente como limitações.

## Como Executar

### Pré-requisitos

- Git.
- Python 3 para os projetos Flask.
- Dependências Python declaradas em `requirements.txt`.
- Node.js compatível com o projeto Express; o runtime real registrado foi Node.js 24.14.0.
- Uma ferramenta aceita pelo enunciado deve ser usada para a execução do desafio na convenção `.claude/skills/refactor-arch/`: Claude Code, Gemini CLI ou OpenAI Codex.
- Para replicar a documentação deste repositório, não é necessário executar o Copilot Agent; a execução real registrada foi feita pelo Copilot Agent no VS Code.

### Estrutura dos projetos

```text
code-smells-project/
ecommerce-api-legacy/
task-manager-api/
reports/
.claude/skills/refactor-arch/
```

### Executar a Skill com Claude Code

O enunciado fornece a convenção Claude como referência:

```bash
cd code-smells-project
claude "/refactor-arch"

cd ../ecommerce-api-legacy
claude "/refactor-arch"

cd ../task-manager-api
claude "/refactor-arch"
```

Ao usar Gemini CLI ou Codex, preserve o SKILL.md e os arquivos de referência e use o mecanismo de Skills equivalente da ferramenta. O nome da pasta também deve seguir a convenção da ferramenta selecionada.

### Validar Projeto 1

```bash
cd code-smells-project
python -m pip install -r requirements.txt
python -m compileall -q .
python tests.py
python app.py
```

Depois acesse `http://localhost:5000/health` e use o README do projeto para conferir a configuração administrativa. Os resultados registrados são 8 testes aprovados e inicialização HTTP aprovada.

### Validar Projeto 2

```bash
cd ecommerce-api-legacy
npm ci
npm test
node --check src/app.js
npm audit --omit=dev
PORT=3001 ADMIN_API_TOKEN=<token> npm start
```

No Windows PowerShell, use `$env:PORT="3001"; $env:ADMIN_API_TOKEN="<token>"; npm start`.

O comando `node --check src/app.js` valida apenas `src/app.js`. O README e `api.http` documentam os fluxos disponíveis. Os resultados registrados são 6 testes aprovados, 23 arquivos com sintaxe JavaScript validada e 0 vulnerabilidades no audit de dependências de produção. A execução real iniciou em `http://localhost:3001`, pois a porta 3000 estava ocupada.

### Validar Projeto 3

```bash
cd task-manager-api
python -m pip install -r requirements.txt
python -m compileall -q .
python seed.py
python -m unittest -v test_app.py
python app.py
```

O projeto sobe em `127.0.0.1:5000` ou conforme a configuração documentada no README do projeto. Os resultados registrados são 11 testes aprovados e os endpoints principais verificados.