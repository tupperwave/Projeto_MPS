# Design

## Context

Ver [proposal.md](proposal.md) e o delta de `operacoes-remotas`. A aplicação já possui portas para os repositórios e o executor SSH, mas a composição atual alterna somente o repositório de usuários. Hosts de descoberta são construídos diretamente a partir do XML do Nmap, e `ActionExecutor` não publica um evento de término para outros componentes.

## Goals / Non-Goals

**Goals:**

- Compor a persistência por uma Abstract Factory com famílias completas em memória e SQLite.
- Introduzir Builder, Observer e Decorator nos fluxos de descoberta, auditoria e execução remota.
- Documentar uma visão C4 e um diagrama de classes que identifiquem os padrões e seus participantes.

**Non-Goals:**

- Alterar os requisitos de negócio de descoberta, auditoria ou relatórios além do limite de saída definido no delta.
- Permitir duas composições de aplicação ativas simultaneamente no mesmo processo.
- Modificar histórico Git remoto, permissões do repositório ou publicar uma versão sem revisão.

## Decisions

### Famílias completas de repositórios

`RepositoryFactory` será uma interface abstrata com um criador por tipo de repositório. `MemoryRepositoryFactory` e `SqliteRepositoryFactory` produzirão todos os contratos, inclusive acesso de usuários e memento. A raiz de composição selecionará a família uma vez; SQLite será o padrão para manter a durabilidade atual. O parâmetro CLI antigo será aceito como alias temporário da escolha de família.

Alternativa considerada: manter a fábrica atual e adicionar classes apenas para os novos repositórios. Isso manteria a composição mista que a revisão anterior identificou como Abstract Factory parcial.

### Escopo da fachada Singleton

`FacadeSingletonController.__new__` manterá uma única instância global no processo. Cada composição registra seu escopo, seus gerentes e o contador; a fachada guarda uma referência fraca ao escopo ativo para não prolongar a vida do banco. Criar outro container troca a composição ativa. A CLI usa um container por execução; dois containers simultâneos não são um modo de execução suportado. Fechar o container ativo desvincula o escopo.

Alternativa considerada: manter uma instância por escopo. Foi descartada porque a revisão da entrega solicitou explicitamente uma única instância da fachada.

### Três padrões novos

- **Builder:** `HostBuilder` converte campos opcionais do XML de descoberta em `Host` sem concentrar a montagem em `interpretar_xml`.
- **Observer:** `ActionEventPublisher` notifica assinantes depois que o resultado e a evidência foram registrados; a implementação inicial registra um resumo estruturado no logger.
- **Decorator:** `OutputLimitedExecutor` envolve qualquer `RemoteExecutorPort` e limita `stdout` e `stderr` ao tamanho já definido pelo domínio, antes de a aplicação e a evidência receberem o resultado.

Alternativa considerada para Observer: fazer a persistência de evidências depender do evento. Foi descartada para manter RF09 obrigatório mesmo quando não houver assinantes configurados.

### Diagramas

Um documento final terá vistas C4 de contexto, containers e componentes, seguidas por um diagrama de classes. O diagrama de classes usará uma cor por padrão e separará os papéis quando uma classe participa de mais de um padrão; uma legenda relacionará padrão, classes e objetivo.

## Risks / Trade-offs

- [Risco] Uma família totalmente em memória não preserva dados entre execuções → SQLite continua como padrão e a escolha em memória fica explícita.
- [Risco] Falha em um assinante não deve apagar evidência nem alterar o resultado remoto → publicação ocorre após persistência e erros de assinantes são isolados.
- [Risco] Duas composições simultâneas usariam a fachada global ligada à mais recente → a raiz de composição documenta e usa um container por processo; testes verificam rebind e liberação do contexto.

## Migration Plan

1. Introduzir os adaptadores em memória que faltam e migrar a fábrica para as duas famílias.
2. Aplicar Decorator e Builder à composição e à leitura do Nmap; ligar o Observer após o registro da evidência.
3. Atualizar contratos, diagramas, documentação de revisão e checklist da Sprint 5.
4. Executar a suíte existente e as verificações OpenSpec; manter dados SQLite e o parâmetro legado compatíveis.

Rollback: reverter a escolha da fábrica e os adaptadores adicionados; o esquema SQLite não muda.
