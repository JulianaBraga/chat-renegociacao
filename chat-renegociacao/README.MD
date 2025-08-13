### Documentação do Projeto: Chatbot de Renegociação

### Visão geral
- **Objetivo**: Assistente de renegociação de dívidas que valida CPF, lista contratos, calcula propostas (prioriza à vista com desconto), registra acordo e gera PIX.

### Fluxo principal
1) Usuário envia mensagem → agente decide tool-calls.
2) CPF validado com `buscar_dados_cliente` → lista dívidas.
3) Seleciona contrato → `calcular_propostas` → apresenta melhor proposta (à vista).
4) Aceitação → `registrar_acordo` + `gerar_pix` → envia PIX.
5) Após pagamento, encerra ou oferece renegociação de outro contrato.

![Arquitetura](src/docs/arquitetura_chat.png)

### Teste do bot
1. Acessar ju_reneg_bot (https://t.me/ju_reneg_bot)
2. Enviar qualquer CPF que caíra no fluxo de mock como elegível e o fluxo seguirá

### Dashboard de métricas
- https://lookerstudio.google.com/s/kWLU8M2RJ3M

### Estrutura de pastas (resumo)
- `chat_renegociacao/`
  - `src/` código da aplicação
  - `src/requirements.txt` dependências da aplicação
  - `src/docs/` arquivos de arquitetura, cenários teste e métricas
  - `src/data/` base mockada para o projeto (com cpf's e dívidas fictícias)

### Arquivos
- **`src/src/agent.py`**: monta prompt, modelo (`ChatOpenAI`) e integra tools no `AgentExecutor` com `RunnableWithMessageHistory`.
- **`src/src/tools.py`**: tools (mock) de negócio:
  - `buscar_dados_cliente(cpf)` → valida e traz dívidas
  - `calcular_propostas(id_divida)` → calcula e retorna `melhor_proposta`
  - `registrar_acordo(cpf, id_divida, id_proposta)` → registra mock
  - `gerar_pix(valor)` → gera PIX “copia e cola” (mock)
- **`src/src/domain.py`**: regras de negócio (proposta à vista; *parcelado [implementação futura]).
- **`src/src/dynamo_history.py`**: persistência de histórico no DynamoDB.
- **`src/src/lambda_function.py`**: manipula inputs, cria agente e retorna a mensagem do agente para a Blip
- **`src/src/data/mock_db.py`**: base mock determinística por CPF.
- **`src/src/config.py`**: variáveis de ambiente.

