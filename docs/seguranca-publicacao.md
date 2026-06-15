# Seguranca para publicar projetos de automacao

Projetos de automacao costumam vazar informacao sem perceber: caminhos,
dominios, tokens, logs, exemplos reais e nomes de maquinas. Esta checklist foi
criada para manter o repositorio publico seguro.

## Nunca commitar

- `.env` real;
- arquivos de cofre;
- chave SSH;
- token de bot;
- token de API;
- cookie;
- banco SQLite real;
- backup real;
- log real;
- URL de webhook real;
- IP real;
- dominio real;
- nomes de maquina pessoal ou corporativa;
- detalhes de hardware.

## Preferir

- `.env.example` com valores vazios ou placeholders.
- `localhost` em exemplos.
- `example.com` quando precisar citar dominio.
- scripts parametrizados por variavel de ambiente.
- dados ficticios em seed.
- README que explica o conceito sem inventario real.

## Comandos uteis antes de publicar

```bash
git status --short
git diff --cached
rg -n "TOKEN|SECRET|PASSWORD|senha|api_key|Authorization|Bearer|PRIVATE KEY"
rg -n "([0-9]{1,3}\\.){3}[0-9]{1,3}"
rg -n "https?://"
```

Revise cada resultado manualmente. Nem todo achado e vazamento, mas todo
vazamento costuma aparecer em uma busca simples.

## Regra pratica

Se a informacao ajuda alguem a identificar ou acessar seu ambiente real, ela nao
deve entrar no repositorio publico.

