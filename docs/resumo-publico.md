# Sistema Multi-Agente Autonomo com IA - Versao publica

Este projeto e uma versao publica e sanitizada de um laboratorio multi-agente
com IA. Ele foi escrito para qualquer pessoa interessada em estudar, adaptar ou
montar uma versao propria em casa.

A ideia e montar um ecossistema onde agentes inteligentes possam apoiar tarefas
tecnicas e administrativas com controle humano, usando:

- servidor Linux ou ambiente local;
- automacoes com n8n;
- scripts operacionais;
- painel central de controle;
- integracao opcional com Telegram;
- memoria e documentacao de procedimentos;
- backend para status, eventos, tarefas e aprovacoes.

O objetivo nao e publicar dados de uma infraestrutura real nem amarrar o projeto
a um publico fechado. O objetivo e mostrar como estruturar uma base propria para
estudo: scripts, backend, automacoes e boas praticas de seguranca.

## Principios

- IA ajuda a executar, mas acoes sensiveis precisam de supervisao.
- Segredos ficam fora do repositorio.
- Cada integracao usa variaveis de ambiente ou cofre.
- O projeto deve ser simples de adaptar em casa.
- O painel central serve como ponto de controle, nao como caixa-preta.

## O que voce pode montar em casa

1. Um backend local com FastAPI.
2. Um banco SQLite para eventos e relatorios.
3. Scripts Linux para coletar status do sistema.
4. Workflows n8n chamando o backend.
5. Um bot Telegram opcional para comandos e notificacoes.
6. Um pequeno painel web ou dashboard usando os endpoints.

Esta versao remove IPs, dominios, credenciais, caminhos reais, nomes de maquinas
e detalhes de hardware.
