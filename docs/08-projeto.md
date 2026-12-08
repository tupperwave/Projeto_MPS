# 8. Projeto

O [Documento do Projeto — Versão 2.2](09-documento-projeto-v2.md) consolida as
entregas, revisões de código e padrões. As vistas finais de contexto,
containers, componentes e classes estão em
[diagrama-final-c4.md](07-arquitetura/diagrama-final-c4.md).

## Organização implementada

- `nethub/domain`: entidades, regras de domínio, portas, `HostBuilder` e erros.
- `nethub/application`: serviços, fachada, comandos, eventos auditados e relatórios.
- `nethub/infrastructure`: famílias de repositórios em memória e SQLite,
  adaptadores externos e `OutputLimitedExecutor`.
- `nethub/presentation`: CLI e TUI.
- `nethub/bootstrap.py`: raiz de composição e seleção da família de persistência.

## Padrões e responsabilidades

- **Ports and Adapters:** serviços dependem das portas do domínio, enquanto
  SQLite, memória, Nmap, SSH e logging implementam adaptadores.
- **Singleton global:** `FacadeSingletonController` é uma única instância por
  processo, ligada à composição ativa e desvinculada quando o container fecha.
- **Facade:** `FacadeSingletonController` reúne operações de anotação, contagem
  de entidades e encaminhamento de comandos.
- **Repository:** as portas no domínio separam serviços dos detalhes das
  famílias de persistência.
- **Abstract Factory:** `RepositoryFactory` tem famílias completas
  `MemoryRepositoryFactory` e `SqliteRepositoryFactory` para hosts, evidências,
  usuários, anotações, acessos e snapshots Memento.
- **Adapter:** `NmapAdapter`, `SshExecutor`, `LinuxLocalNetworkDetector` e
  `PythonLoggingAdapter` adaptam ferramentas externas às portas.
- **Template Method:** `AccessReportTemplate` define as etapas comuns para
  relatórios texto, HTML e PDF.
- **Command:** comandos concretos encapsulam criar, consultar, listar, atualizar,
  excluir e desfazer uma anotação.
- **Memento:** `MementoAnotacao` guarda o estado anterior à atualização mais
  recente para permitir um desfazer.
- **Builder:** `HostBuilder` monta hosts descobertos a partir de campos
  opcionais, sem acoplar o domínio ao XML do Nmap.
- **Observer:** `ActionEventPublisher` notifica interessados após a evidência
  ser persistida; falhas de assinantes não mudam o resultado auditado.
- **Decorator:** `OutputLimitedExecutor` acrescenta o limite de saída e erro
  remotos sem alterar a porta do executor.
- **Injeção de dependência:** `bootstrap.py` compõe serviços, repositórios e
  adaptadores fora dos casos de uso.
- **Responsabilidade única:** contagem, relatórios, execução e persistência
  permanecem em componentes separados.

Os três padrões adicionais desta entrega são **Builder**, **Observer** e
**Decorator**. Seus participantes, cores e objetivos estão explicados no
[diagrama final](07-arquitetura/diagrama-final-c4.md). SQLite é o padrão; a
seleção de memória torna toda a família de persistência volátil.

O processo usa uma composição de aplicação ativa por vez. Requisitos sem definição suficiente nas fontes permanecem como pendências, em
especial RF20–RF28 e a decisão sobre CRUD integral para `Usuario`.
