# Backend do Hermes Central publico

Este backend e uma versao reduzida e publica do conceito Hermes Central. Ele
serve para estudo e para demonstrar os contratos principais sem expor a
infraestrutura real.

## Recursos

- `GET /api/health`
- `POST /api/infra/report`
- `GET /api/infra/latest`
- `GET /api/tasks`
- `POST /api/tasks`
- `GET /api/actions/pending`
- `POST /api/actions/{action_id}/approve`
- `POST /api/actions/{action_id}/reject`

## Rodar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --host localhost --port 8000
```

## Seguranca

`POST /api/infra/report` exige o cabecalho `X-Dukh-Ingest-Key`. Em ambiente
local, a chave padrao e apenas didatica. Troque em qualquer maquina
compartilhada.

