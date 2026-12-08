# Tasks

## 1. Abstract Factory e persistência

- [x] 1.1 Implementar as famílias completas SQLite e memória, incluindo acessos e mementos, e selecionar a família na raiz de composição; verificar com os testes de fábrica, usuários e anotações.
- [x] 1.2 Atualizar opção de persistência e compatibilidade da CLI, e documentar o padrão; verificar os testes da CLI e exemplos do README.

## 2. Decorator e saída remota

- [x] 2.1 Aplicar o limite de 65.536 caracteres a `stdout` e `stderr` por um Decorator de `RemoteExecutorPort`; verificar resultados normais, truncados e persistidos em evidência.

## 3. Builder e descoberta

- [x] 3.1 Implementar `HostBuilder` e usá-lo ao converter hosts do XML do Nmap; verificar construção de host com hostname, portas e campos opcionais.

## 4. Observer e auditoria

- [x] 4.1 Publicar eventos após persistir evidências, ligar o observador de log e isolar falhas de assinantes; verificar notificação de sucesso, falha e cancelamento.

## 5. Revisões e documentação final

- [x] 5.1 Tornar a fachada um Singleton global ligado à composição ativa e atualizar checklist/revisões; verificar identidade, rebind, liberação e coerência com CONTRIBUTING/histórico.
- [x] 5.2 Entregar vistas C4 e diagrama de classes colorido com legenda de todos os padrões, classes participantes e objetivo; verificar links, cercas Mermaid e sintaxe de cores pelo formato oficial.

## 6. Integração

- [x] 6.1 Executar a suíte completa e validar specs e change com `openspec validate --all`; registrar os resultados e corrigir falhas antes de concluir.

## Workflow follow-up

- Revisar os artefatos concluídos antes de arquivar a change.
- Integrar esta branch a `dev` por Pull Request e proteger `main` nas configurações do repositório, quando houver acesso ao Git remoto.
