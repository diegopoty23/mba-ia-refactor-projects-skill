# Estratégia de Validação Pós-Refatoração



## 1. Objetivo



Definir procedimentos para verificar se a refatoração arquitetural foi concluída corretamente, preservando o comportamento esperado da aplicação.



A validação deve considerar a stack, as versões das dependências, os testes disponíveis e os contratos existentes.



Não considerar uma refatoração concluída apenas porque os arquivos foram reorganizados.



## 2. Validação inicial



Antes de modificar o projeto:



- Identificar os comandos de instalação e execução.

- Identificar a versão da linguagem e do framework.

- Identificar dependências e versões instaladas.

- Identificar testes existentes.

- Identificar endpoints e funcionalidades principais.

- Registrar erros preexistentes.

- Verificar se a aplicação inicia no estado original, quando possível.



Essa etapa estabelece uma referência para comparar os resultados posteriores.



## 3. Validação de dependências



- Verificar se todas as dependências necessárias estão declaradas.

- Verificar compatibilidade entre bibliotecas e versões.

- Evitar atualizações desnecessárias.

- Não introduzir dependências sem justificativa.

- Verificar imports e referências após movimentação de arquivos.

- Confirmar que os comandos de instalação continuam válidos.



## 4. Validação estrutural MVC



- Verificar se as rotas encaminham as requisições para os controllers.

- Verificar se os controllers coordenam o fluxo da aplicação.

- Verificar se as regras de negócio estão nas camadas apropriadas.

- Verificar se os models representam as entidades e suas operações de persistência.

- Verificar se services e repositories possuem responsabilidades claras, quando utilizados.

- Verificar se não foram criadas dependências circulares.

- Verificar se a estrutura atende às características da stack utilizada.



Não criar camadas vazias ou abstrações sem benefício concreto.



## 5. Testes automatizados



Executar, conforme a disponibilidade do projeto:



- Testes unitários.

- Testes de integração.

- Testes dos services.

- Testes dos repositories.

- Testes dos controllers e rotas.

- Testes de regressão.



Quando não existirem testes:



- Identificar os fluxos críticos.

- Criar testes mínimos quando viável.

- Registrar as funcionalidades verificadas manualmente.

- Documentar limitações de cobertura.



Não remover testes existentes apenas para fazer a suíte passar.



## 6. Validação específica para Python e Flask



Verificar:



- Imports dos módulos e pacotes.

- Inicialização da aplicação.

- Registro correto de Blueprints.

- Configuração do banco de dados.

- Inicialização controlada das extensões.

- Compatibilidade com as versões instaladas.

- Serialização das respostas.

- Tratamento de exceções.

- Funcionamento dos endpoints principais.



Comandos de referência, adaptáveis ao projeto:



```bash

python -m compileall .

python -m pytest

python app.py

```



Quando houver Application Factory, validar também a criação da aplicação por meio de `create_app()` e do cliente de testes do Flask.



## 7. Validação específica para Node.js e Express



Verificar:



- Imports e exports dos módulos.

- Inicialização do Express.

- Registro de middlewares.

- Registro correto das rotas.

- Configuração de variáveis de ambiente.

- Conexão com o banco de dados.

- Tratamento de erros síncronos e assíncronos.

- Separação entre aplicação e inicialização do servidor.

- Funcionamento dos endpoints principais.



Comandos de referência, adaptáveis ao projeto:



```bash

npm install

npm test

npm start

```



Executar somente os comandos disponíveis e definidos pelo projeto. Não presumir que scripts de teste ou inicialização existem.



## 8. Validação de endpoints



Para cada endpoint relevante:



- Verificar método HTTP e caminho.

- Verificar parâmetros e corpo da requisição.

- Verificar códigos HTTP.

- Verificar formato das respostas.

- Verificar comportamento com dados válidos.

- Verificar comportamento com dados inválidos.

- Verificar comportamento para registros inexistentes.

- Verificar autenticação e autorização quando aplicáveis.

- Verificar persistência e integridade dos dados.



Preservar contratos existentes, exceto quando uma correção aprovada exigir mudança.



## 9. Validação de segurança



- Confirmar uso de consultas parametrizadas.

- Confirmar ausência de credenciais reais no código.

- Confirmar que respostas públicas não expõem senhas.

- Confirmar que senhas não são armazenadas em texto puro ou hash inadequado.

- Verificar proteção dos endpoints administrativos.

- Verificar controles de autenticação e autorização.

- Verificar configurações apropriadas para produção.

- Verificar logs sem dados sensíveis.



A validação estática não substitui testes específicos de segurança.



## 10. Validação de regressão



Comparar o comportamento anterior e posterior:



- Rotas e métodos HTTP.

- Códigos de resposta.

- Estrutura dos dados retornados.

- Regras de negócio.

- Operações de criação, leitura, atualização e exclusão.

- Relacionamentos e integridade do banco.

- Tratamento de erros.



Registrar alterações intencionais de comportamento e suas justificativas.



## 11. Critérios de aprovação



A refatoração será considerada aprovada quando:



- A aplicação puder ser inicializada.

- Os imports e módulos estiverem corretos.

- A estrutura MVC estiver coerente.

- Os testes disponíveis forem executados.

- Os endpoints principais forem validados.

- Os problemas tratados não apresentarem mais as falhas identificadas.

- Não forem introduzidas regressões conhecidas.

- As limitações encontradas estiverem documentadas.



## 12. Registro dos resultados



Para cada projeto, registrar:



- Comandos executados.

- Resultado dos testes.

- Resultado da inicialização.

- Endpoints verificados.

- Findings corrigidos.

- Findings parcialmente corrigidos ou pendentes.

- Problemas preexistentes.

- Limitações da validação.

- Evidências e logs relevantes.



Não declarar testes aprovados quando não tiverem sido executados.



## 13. Relatório final



O relatório de auditoria deve ser atualizado com uma seção de resultados da refatoração contendo:



| Item | Resultado |

|---|---|

| Estrutura MVC | Aprovada / Parcial / Pendente |

| Inicialização | Aprovada / Falhou / Não executada |

| Testes automatizados | Aprovados / Falharam / Não disponíveis |

| Endpoints | Aprovados / Parcial / Não executados |

| Segurança | Corrigida / Parcial / Pendente |

| Regressões | Nenhuma identificada / Identificadas |



A conclusão deve refletir somente evidências verificadas.

