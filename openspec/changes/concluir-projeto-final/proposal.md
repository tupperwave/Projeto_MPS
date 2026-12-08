# Proposal

## Why

A revisão das entregas anteriores apontou uma Abstract Factory incompleta e documentação divergente sobre os padrões. A Sprint 5 já tem Command e Memento, mas a entrega final ainda precisa consolidar as revisões, acrescentar três padrões ligados aos requisitos e apresentar uma visão C4 e um diagrama de classes final verificáveis.

## What Changes

- Substituir a fábrica concreta por uma Abstract Factory com famílias completas de repositórios em memória e SQLite.
- Tornar `FacadeSingletonController` uma instância global por processo, vinculada à composição ativa, e manter suas operações delegadas por Command.
- Implementar Builder na construção de hosts descobertos, Observer para eventos de ações auditadas e Decorator para limitar saídas de execução remota.
- Atualizar a documentação das revisões, da Sprint 5, dos padrões e do diagrama final com vistas C4, cores por padrão, classes participantes e objetivos.
- Especificar o limite de saída das operações remotas, coerente com o limite de 64 KiB já adotado para evidências.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `operacoes-remotas`: explicitar o limite aplicado às saídas remotas retornadas e registradas.

## Impact

Afeta a composição em `nethub/bootstrap.py`, as fábricas e repositórios da infraestrutura, o tratamento de resultados remotos, a construção de hosts na descoberta, os testes correspondentes, a CLI e os documentos em `docs/` e `openspec/`. Não adiciona dependências externas.
