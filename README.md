# Dukh - Sistema Multi-Agente Autonomo com IA

Repositorio publico e sanitizado do projeto Dukh, uma experiencia de laboratorio
para montar um ecossistema multi-agente com IA, automacoes, servidor Linux,
n8n, Telegram, scripts operacionais e um painel central inspirado no Hermes
Central.

Este repositorio foi preparado para estudo e reproducao em casa. Ele nao contem
credenciais, IPs, dominio real, nomes de maquinas, dados de hardware, caminhos
privados, arquivos de cofre, logs reais ou inventario do ambiente original.

## O que existe aqui

- `docs/feedz-resumo.md`: resumo curto para compartilhar a ideia do projeto.
- `docs/tutorial-monte-em-casa.md`: passo a passo para montar uma versao local.
- `docs/arquitetura.md`: desenho logico das camadas do sistema.
- `docs/seguranca-publicacao.md`: checklist de seguranca antes de publicar.
- `backend/`: backend FastAPI simplificado do Hermes Central.
- `scripts/linux/`: scripts Linux genericos para coleta, backup e diagnostico.
- `.env.example`: variaveis esperadas sem nenhum valor sensivel.

## Ideia do projeto

O Dukh junta quatro partes:

1. Um servidor Linux como base operacional.
2. Automacoes com n8n e scripts.
3. Um painel central para status, aprovacoes e rotinas.
4. Agentes de IA coordenando tarefas com supervisao humana.

A proposta nao e copiar uma infraestrutura privada. A proposta e mostrar um
modelo replicavel: qualquer pessoa pode adaptar a arquitetura em um servidor
proprio, uma VPS pequena ou uma maquina local.

## Rodar o backend localmente

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --host localhost --port 8000
```

Depois abra:

```text
http://localhost:8000/docs
```

## Enviar um relatorio Linux local

Em outra janela:

```bash
python scripts/linux/collect_linux_status.py --api http://localhost:8000 --print-json
```

Para publicar no backend, configure `DUKH_INGEST_KEY` no `.env` do backend e
tambem no ambiente do script.

## Aviso de seguranca

Nunca publique:

- tokens, senhas, chaves privadas ou `.env` real;
- IP publico ou privado da sua infraestrutura;
- dominio real, tunnel real ou webhook real;
- detalhes de hardware pessoal ou corporativo;
- logs com cabecalhos, cookies, sessoes ou nomes de usuarios;
- caminhos internos que revelem organizacao do servidor.

Use `.env.example` para documentar variaveis e mantenha os valores reais em um
cofre, gerenciador de segredos ou variaveis do ambiente.

## Status

Esta e uma versao publica de referencia. Ela e menor que o sistema privado real
por decisao de seguranca.

