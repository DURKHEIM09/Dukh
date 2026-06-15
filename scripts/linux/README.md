# Scripts Linux

Scripts genericos para uma versao caseira do Dukh.

Eles nao dependem de caminhos, dominios, IPs ou credenciais reais. Ajuste por
variaveis de ambiente ou argumentos.

## Coletar status

```bash
python scripts/linux/collect_linux_status.py --api http://localhost:8000 --print-json
```

## Backup SQLite

```bash
python scripts/linux/backup_sqlite.py --db backend/data/dukh.db --out-dir backups --keep 10
```

## Docker

```bash
bash scripts/linux/docker_status.sh
```

## Atualizacao basica

```bash
bash scripts/linux/update_server.sh
```

Leia o script antes de rodar em servidor real.

