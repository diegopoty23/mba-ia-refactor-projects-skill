# Checklist de Auditoria Arquitetural



## 1. Objetivo



Este checklist orienta a análise técnica de aplicações legadas antes de qualquer refatoração.



Deve ser aplicado de forma independente a cada projeto, respeitando sua linguagem, framework, dependências e arquitetura existente.



A auditoria é inicialmente estática. Quando necessário, testes e execução controlada devem complementar as evidências.



## 2. Identificação e stack



- [ ] Identificar linguagem e versão.

- [ ] Identificar framework e versão.

- [ ] Identificar banco de dados e driver/ORM.

- [ ] Identificar dependências e suas versões.

- [ ] Identificar comandos de instalação e inicialização.

- [ ] Identificar testes, ferramentas de lint e configuração.

- [ ] Identificar pontos de entrada da aplicação.

- [ ] Identificar estrutura de diretórios e módulos principais.



## 3. Arquitetura e responsabilidades



- [ ] Verificar separação entre rotas, controllers, services e models.

- [ ] Identificar módulos ou classes com responsabilidades excessivas.

- [ ] Verificar dependências entre camadas.

- [ ] Identificar regras de negócio implementadas diretamente nas rotas.

- [ ] Identificar acesso ao banco de dados fora da camada apropriada.

- [ ] Verificar duplicação de responsabilidades.

- [ ] Verificar acoplamento excessivo.

- [ ] Avaliar se a estrutura MVC é adequada à stack.

- [ ] Identificar oportunidades de refatoração incremental.



## 4. Segurança



- [ ] Verificar possibilidade de SQL Injection.

- [ ] Verificar exposição de senhas, tokens e dados sensíveis.

- [ ] Verificar armazenamento e validação de senhas.

- [ ] Identificar credenciais e segredos hardcoded.

- [ ] Verificar autenticação nos endpoints protegidos.

- [ ] Verificar autorização e controle de papéis.

- [ ] Verificar exposição de funcionalidades administrativas.

- [ ] Verificar configurações inseguras de produção.

- [ ] Verificar validação e sanitização das entradas.

- [ ] Verificar logs que possam expor informações sensíveis.



## 5. Banco de dados e persistência



- [ ] Verificar consultas parametrizadas.

- [ ] Identificar consultas repetidas ou N+1.

- [ ] Verificar operações que precisam de transações.

- [ ] Verificar tratamento de erros de persistência.

- [ ] Avaliar gerenciamento do ciclo de vida das conexões.

- [ ] Verificar integridade referencial e relacionamentos.

- [ ] Identificar consultas e operações duplicadas.

- [ ] Avaliar paginação e volume de dados carregados.

- [ ] Verificar compatibilidade das APIs do ORM com a versão instalada.



## 6. Desempenho



- [ ] Identificar consultas desnecessárias.

- [ ] Identificar processamento repetido.

- [ ] Verificar carregamento excessivo de registros.

- [ ] Avaliar uso de cache e seu ciclo de vida.

- [ ] Identificar operações bloqueantes ou potencialmente lentas.

- [ ] Verificar oportunidades de agregação no banco.

- [ ] Registrar limitações de desempenho observadas.



## 7. Qualidade e manutenção



- [ ] Identificar código duplicado.

- [ ] Identificar funções e métodos excessivamente longos.

- [ ] Identificar classes ou módulos com baixa coesão.

- [ ] Identificar nomes pouco claros.

- [ ] Identificar constantes e valores de domínio espalhados.

- [ ] Identificar imports e dependências aparentemente não utilizados.

- [ ] Verificar tratamento de exceções.

- [ ] Verificar mensagens de erro e logging.

- [ ] Identificar APIs deprecated ou obsoletas.

- [ ] Verificar documentação e instruções de execução.



## 8. Testabilidade e funcionamento



- [ ] Identificar testes existentes.

- [ ] Avaliar cobertura dos principais fluxos.

- [ ] Identificar dependências que dificultam testes isolados.

- [ ] Verificar possibilidade de inicialização controlada.

- [ ] Identificar endpoints principais.

- [ ] Identificar contratos de entrada e saída.

- [ ] Registrar limitações que impeçam a execução dos testes.



## 9. Classificação dos findings



Cada finding deve possuir:



- Identificador único.

- Severidade.

- Arquivo e linhas afetadas.

- Descrição objetiva do problema.

- Evidência observável no código.

- Impacto técnico ou de segurança.

- Recomendação de correção.

- Padrão de refatoração aplicável, quando houver.



### Critérios de severidade



| Severidade | Critério |

|---|---|

| CRITICAL | Vulnerabilidade grave, exposição relevante ou possibilidade de comprometimento significativo. |

| HIGH | Risco elevado de segurança, integridade, disponibilidade ou funcionamento. |

| MEDIUM | Problema relevante de arquitetura, desempenho, manutenção ou confiabilidade. |

| LOW | Melhoria localizada de legibilidade, organização ou padronização. |



Não classificar um problema como vulnerabilidade confirmada quando houver apenas indícios. Registrar a limitação da evidência.



## 10. Regras para elaboração do relatório



- Apresentar pelo menos cinco findings por projeto.

- Incluir pelo menos um finding CRITICAL ou HIGH.

- Incluir evidências com arquivo e linhas.

- Evitar findings duplicados para o mesmo problema.

- Separar fatos observados de hipóteses.

- Não inventar comportamentos que não foram verificados.

- Registrar os pontos que precisam de validação dinâmica.

- Priorizar problemas de maior risco.

- Relacionar findings aos padrões do catálogo de antipatterns e do playbook.



## 11. Controle antes da refatoração



- [ ] Auditoria concluída.

- [ ] Findings documentados.

- [ ] Evidências verificadas.

- [ ] Prioridades definidas.

- [ ] Plano de refatoração elaborado.

- [ ] Impactos e riscos identificados.

- [ ] Relatório apresentado ao usuário.

- [ ] Autorização explícita recebida.



**Regra obrigatória:** não modificar arquivos do projeto antes da conclusão da auditoria e da autorização explícita do usuário para iniciar a refatoração.

