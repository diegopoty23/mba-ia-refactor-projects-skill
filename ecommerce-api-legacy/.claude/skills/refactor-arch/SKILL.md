---
name: refactor-arch
description: Analyze, audit and refactor legacy applications into MVC architecture. Supports multiple programming languages and frameworks, including Python/Flask and JavaScript/Node.js/Express. Use when evaluating architectural problems, identifying code smells, planning MVC migrations or safely refactoring legacy projects.
---

# Skill: Refatoração Arquitetural para MVC

## 1. Objetivo

Analisar aplicações legadas, identificar problemas arquiteturais e técnicos e orientar sua refatoração para uma arquitetura MVC (Model-View-Controller).

A Skill deve ser agnóstica de linguagem e framework. Deve adaptar suas recomendações à stack identificada no projeto, sem impor tecnologias desnecessárias.

Stacks de referência:
- Python com Flask.
- JavaScript com Node.js e Express.
- Outras linguagens e frameworks, conforme identificados na análise.

## 2. Regras obrigatórias

1. Nunca modificar arquivos durante as fases de análise e auditoria.
2. Não presumir a arquitetura, as dependências ou as funcionalidades do sistema: inspecionar o código existente.
3. Preservar o comportamento funcional e os contratos das APIs, salvo quando uma alteração for explicitamente aprovada.
4. Não introduzir dependências sem justificar sua necessidade.
5. Identificar APIs deprecated, obsoletas ou incompatíveis com as versões utilizadas.
6. Registrar evidências concretas para cada finding, incluindo arquivo e linhas.
7. Diferenciar problemas comprovados de riscos que precisam de validação.
8. Não inventar resultados de testes ou afirmar que a aplicação funciona sem executar as validações.
9. Não remover funcionalidades existentes apenas para simplificar a refatoração.
10. Utilizar os documentos da pasta `references/` como orientação complementar.

## 3. Fluxo obrigatório

A execução deve seguir rigorosamente três fases sequenciais.

### Fase 1 — Análise da stack e arquitetura

Objetivo: compreender o projeto antes de propor qualquer mudança.

Atividades:

1. Identificar linguagem, framework, bibliotecas e versões.
2. Examinar a estrutura de diretórios e arquivos.
3. Identificar os pontos de entrada da aplicação.
4. Mapear rotas, controllers, models, services, acesso a dados e integrações.
5. Identificar responsabilidades misturadas e dependências entre módulos.
6. Verificar configurações, inicialização e gerenciamento de dependências.
7. Identificar testes existentes e instruções para executar a aplicação.
8. Consultar os princípios arquiteturais aplicáveis em `references/architecture-principles.md`.

Resultado esperado:

Apresentar um diagnóstico contendo:
- Stack identificada.
- Arquitetura atual.
- Estrutura de diretórios.
- Fluxo de execução.
- Principais problemas observados.
- Proposta de organização MVC compatível com o projeto.

**Restrições:** não criar, editar, excluir ou mover arquivos.

### Fase 2 — Auditoria e plano de refatoração

Objetivo: identificar e documentar os problemas antes de qualquer alteração.

Atividades:

1. Executar uma auditoria dos arquivos relevantes.
2. Consultar `references/antipattern-catalog.md`.
3. Identificar code smells, violações de responsabilidade, problemas de segurança e APIs deprecated.
4. Consultar `references/audit-checklist.md`.
5. Registrar evidências com arquivo, linhas e descrição.
6. Classificar cada finding por severidade:
   - CRITICAL: vulnerabilidade ou falha grave com impacto elevado.
   - HIGH: problema importante de segurança, integridade ou arquitetura.
   - MEDIUM: problema relevante de manutenção, desempenho ou qualidade.
   - LOW: melhoria de legibilidade, organização ou padronização.
7. Apresentar o plano de refatoração, com prioridade e impacto esperado.
8. Identificar riscos de regressão e funcionalidades que precisam de testes.

A auditoria deve identificar pelo menos cinco findings relevantes por projeto, incluindo no mínimo:
- Um finding CRITICAL ou HIGH.
- Dois findings MEDIUM.
- Dois findings LOW.

Não inventar problemas para atingir a quantidade mínima. Quando uma categoria não possuir evidência legítima, registrar essa limitação e justificar.

Resultado esperado:

Gerar um relatório Markdown em:

`reports/audit-project-<numero>.md`

O relatório deve conter:
- Identificação do projeto e stack.
- Resumo executivo.
- Arquitetura atual.
- Findings com ID, severidade, arquivo, linhas, evidência, impacto e recomendação.
- Proposta de arquitetura MVC.
- Plano de refatoração priorizado.
- Estratégia de validação.
- Limitações da análise.

#### Ponto obrigatório de aprovação

Ao concluir a auditoria, apresentar os findings e o plano ao usuário.

**Interromper a execução e aguardar autorização explícita antes de modificar qualquer arquivo.**

Não interpretar silêncio, continuidade da conversa ou pedidos de esclarecimento como autorização.

### Fase 3 — Refatoração MVC e validação

Esta fase só pode começar após autorização explícita do usuário.

Atividades:

1. Consultar `references/refactoring-playbook.md`.
2. Criar ou reorganizar os módulos MVC conforme a stack.
3. Separar responsabilidades de rotas/controllers, regras de negócio e persistência.
4. Remover duplicações e corrigir os problemas aprovados na auditoria.
5. Tratar vulnerabilidades identificadas, preservando os contratos funcionais quando possível.
6. Atualizar chamadas de APIs deprecated quando necessário e compatível.
7. Atualizar imports, configurações e pontos de entrada.
8. Preservar as funcionalidades e os dados existentes.
9. Criar ou atualizar testes relevantes.
10. Consultar `references/validation-strategy.md`.

#### Validação obrigatória

Após a refatoração:

- Instalar ou verificar dependências conforme as instruções do projeto.
- Executar testes automatizados existentes.
- Executar verificações adicionais relevantes.
- Inicializar a aplicação.
- Verificar os endpoints principais.
- Validar fluxos essenciais e tratamento de erros.
- Comparar os resultados com o comportamento anterior.

Se alguma validação não puder ser executada, registrar o motivo. Nunca declarar sucesso sem evidência.

Resultado esperado:

Apresentar:
- Arquivos criados, modificados ou removidos.
- Problemas corrigidos.
- Decisões arquiteturais.
- Testes executados e resultados.
- Endpoints verificados.
- Problemas pendentes e limitações.
- Comparação da arquitetura antes e depois.

## 4. Organização MVC esperada

A organização deve respeitar a stack e as convenções do projeto.

Responsabilidades conceituais:

- **Model:** entidades, persistência e representação dos dados.
- **View:** apresentação ou representação da resposta, quando aplicável.
- **Controller:** recebe requisições, coordena o fluxo e produz respostas.
- **Service:** concentra regras de negócio e operações que não devem ficar nos controllers.
- **Repository/DAO:** abstrai o acesso aos dados quando essa separação fizer sentido.

Em APIs REST, a View pode ser representada por serializers, schemas ou objetos de resposta JSON. Não criar uma camada de interface gráfica artificialmente.

## 5. Documentação de referência

Consultar os seguintes documentos conforme a necessidade:

- `references/architecture-principles.md`
- `references/antipattern-catalog.md`
- `references/refactoring-playbook.md`
- `references/audit-checklist.md`
- `references/validation-strategy.md`

## 6. Diretriz final

A prioridade é realizar uma refatoração segura, incremental, justificável e verificável.

A Skill deve compreender primeiro, auditar depois, solicitar aprovação e somente então modificar o código.