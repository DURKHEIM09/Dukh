# Tutorial: montar uma versao em casa

Este roteiro cria uma versao local do Dukh sem depender de dados privados.

## 1. Pre-requisitos

- Python 3.11 ou superior.
- Git.
- Docker e Docker Compose, se quiser usar n8n.
- Uma maquina Linux local, uma VM ou uma VPS pequena.
- Opcional: conta Telegram para criar um bot de testes.

## 2. Clonar o projeto

```bash
git clone https://github.com/DURKHEIM09/Dukh.git
cd Dukh
```

## 3. Configurar o backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
```

Edite `.env` e troque `DUKH_INGEST_KEY` por uma chave local sua. Nao publique
esse valor.

Suba a API:

```bash
uvicorn app.main:app --reload --host localhost --port 8000
```

Teste:

```bash
curl http://localhost:8000/api/health
```

## 4. Enviar status do Linux para a API

Em outro terminal, na raiz do repositorio:

```bash
export DUKH_INGEST_KEY="use-a-mesma-chave-do-env"
python scripts/linux/collect_linux_status.py --api http://localhost:8000
```

Veja o ultimo relatorio:

```bash
curl http://localhost:8000/api/infra/latest
```

## 5. Rodar n8n opcionalmente

Crie um `docker-compose.yml` proprio ou use sua instalacao atual do n8n. Um
workflow simples pode:

1. Rodar em horario fixo.
2. Chamar `GET /api/health`.
3. Chamar um script local ou webhook.
4. Registrar o resultado em `POST /api/tasks`.

Nao coloque credenciais do n8n no repositorio. Use o gerenciador de credenciais
do proprio n8n.

## 6. Integrar Telegram opcionalmente

1. Crie um bot de teste.
2. Guarde o token fora do git.
3. Configure `DUKH_TELEGRAM_BOT_TOKEN` no ambiente.
4. Crie um workflow n8n ou um worker Python para enviar notificacoes.

Para estudo, comece com notificacoes simples. Deixe comandos destrutivos para
uma fase posterior com aprovacao humana.

## 7. Checklist antes de publicar sua versao

- `.env` real esta fora do git.
- O banco SQLite real esta fora do git.
- Logs reais estao fora do git.
- Dominios, IPs e nomes de maquinas foram removidos.
- Nenhum token aparece em README, docs, scripts ou historico de commit.
- Scripts destrutivos pedem confirmacao ou estao claramente marcados.

## 8. Proximos passos

- Criar painel web com login.
- Adicionar fila de aprovacao.
- Registrar execucoes de automacao.
- Criar workers para tarefas especificas.
- Separar ambiente local, homologacao e producao.

