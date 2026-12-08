# 7. Arquitetura

O diagrama final apresenta as vistas C4 de contexto, containers e componentes,
além do diagrama de classes colorido por padrão: [arquitetura C4 e classes
finais](diagrama-final-c4.md). O diagrama amplo anterior está preservado em
[`Diagram.md`](Diagram.md) como histórico da arquitetura até a Sprint 5.

## Camadas do sistema

### Domínio

Localizado em `nethub/domain`. Contém entidades, objetos de valor, regras de
validação, exceções e portas. `HostBuilder` monta a entidade `Host` a partir dos
campos opcionais recebidos na descoberta.

### Aplicação

Localizada em `nethub/application`. Contém serviços de caso de uso, a fachada e
os comandos de anotação, a publicação de eventos de ações e os relatórios de
acesso. Os serviços dependem das portas definidas no domínio.

### Infraestrutura

Localizada em `nethub/infrastructure`. Implementa os adaptadores SQLite e
memória, Nmap, SSH, logging e a decoração que limita resultados remotos. As
famílias de repositórios são criadas por `MemoryRepositoryFactory` ou
`SqliteRepositoryFactory`.

### Apresentação e composição

`nethub/presentation` contém CLI e TUI. `nethub/bootstrap.py` seleciona a
família de persistência e compõe serviços, adaptadores e fachada. SQLite é a
opção padrão; a família em memória é volátil.

## Padrões de projeto aplicados

- **Singleton global:** `FacadeSingletonController` tem uma única instância por
  processo e se liga à composição ativa; ao fechar o container, o vínculo é
  removido. A CLI usa uma composição por processo.
- **Facade:** `FacadeSingletonController` encaminha os casos de uso, a contagem
  de entidades e os comandos de anotações.
- **Repository:** as portas do domínio são implementadas pelas famílias
  completas `Memory*Repository` e `Sqlite*Repository`.
- **Abstract Factory:** `RepositoryFactory` define os produtos; as fábricas
  concretas de memória e SQLite criam a família inteira.
- **Adapter:** Nmap, cliente SSH, detector de rede local e logging são adaptados
  às portas usadas pela aplicação.
- **Template Method:** `AccessReportTemplate` fixa a geração em texto, HTML e
  PDF.
- **Command:** os comandos de anotação encapsulam operações encaminhadas pela
  fachada e executadas pelo invoker.
- **Memento:** `MementoAnotacao` guarda o estado anterior à atualização mais
  recente e permite um desfazer.
- **Builder:** `HostBuilder` monta hosts descobertos sem acoplar o domínio ao
  XML do Nmap.
- **Observer:** `ActionEventPublisher` notifica observadores após a evidência
  ser gravada; falhas de observadores são registradas sem apagar a auditoria.
- **Decorator:** `OutputLimitedExecutor` limita `stdout` e `stderr` mantendo a
  porta `RemoteExecutorPort`.

Cada padrão e suas classes participantes estão descritos em
[diagrama-final-c4.md](diagrama-final-c4.md).

## Contribuição e decisões

O fluxo de branches e commits está descrito em [`CONTRIBUTING.md`](../../CONTRIBUTING.md).
Decisões aprovadas devem receber IDs `ADR-nnnn` em `adr/`. A integração desta
entrega reconciliada em `dev` ainda depende do Pull Request correspondente.
