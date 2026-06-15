# Arquitetura publica do Dukh

```mermaid
flowchart TD
    User["Usuario"] --> Telegram["Telegram ou interface web"]
    Telegram --> Gateway["Gateway de comandos"]
    Gateway --> Approval["Camada de aprovacao"]
    Approval --> Backend["Hermes Central API"]
    Backend --> DB["SQLite ou Postgres"]
    Backend --> Scripts["Scripts operacionais"]
    Backend --> N8N["n8n"]
    N8N --> Services["APIs e servicos autorizados"]
    Scripts --> Linux["Servidor Linux ou VM local"]
    Agent["Agente de IA"] --> Gateway
    Agent --> Docs["Memoria, docs e skills"]
```

## Camadas

### Interface

Pode ser Telegram, painel web, CLI ou uma combinacao. A interface recebe
pedidos, mostra status e solicita aprovacao para acoes sensiveis.

### Gateway de comandos

Transforma mensagens em intencoes tecnicas. Ele nao deve executar tudo
diretamente. Acoes sensiveis precisam passar pela camada de aprovacao.

### Backend central

Mantem endpoints de status, eventos, tarefas, relatorios de infraestrutura e
acoes pendentes. Nesta versao publica, ele usa SQLite para ser simples.

### Scripts operacionais

Executam diagnosticos e tarefas pequenas. Scripts devem ser idempotentes quando
possivel, registrar saida de forma limpa e nunca imprimir segredos.

### Automacoes n8n

Orquestram rotinas, webhooks e integracoes. Credenciais ficam no n8n ou em cofre,
nunca em arquivos versionados.

### Agentes

Agentes de IA podem ler contexto, propor acoes, gerar scripts e operar tarefas
autorizadas. Eles devem respeitar limites de seguranca e registrar o que fazem.

## Fluxo de aprovacao recomendado

1. Usuario pede uma acao.
2. Agente interpreta e monta plano.
3. Backend registra uma acao pendente.
4. Usuario aprova ou reprova.
5. Worker executa somente apos aprovacao.
6. Resultado fica registrado em evento.

## Dados que nao pertencem ao repo publico

- inventario real de servidores;
- hostnames reais;
- IPs;
- dominios reais;
- tokens;
- webhooks;
- logs reais;
- chaves privadas;
- dumps de banco;
- nomes de usuarios internos.

