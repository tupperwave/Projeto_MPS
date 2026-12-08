# Arquitetura final: C4 e classes

**Projeto:** NetHub · **Atualizado:** 08/12/2026

O documento reúne as vistas C4 de contexto, containers e componentes e o modelo
de classes final. O diagrama de classes usa uma cor para o papel principal de
cada participante; quando uma classe participa de dois padrões, a seção textual
explica os dois papéis.

## 1. C4 — contexto do sistema

```mermaid
flowchart LR
    operador["Pessoa<br/>Administrador ou operador autorizado"]
    nethub(["Sistema<br/>NetHub: descobrir, inventariar e operar hosts"])
    nmap["Sistema externo<br/>Nmap: varredura autorizada"]
    hosts["Sistemas externos<br/>Hosts gerenciados via SSH"]

    operador -->|usa CLI ou TUI| nethub
    nethub -->|solicita descoberta no escopo autorizado| nmap
    nethub -->|executa comandos autorizados| hosts
```

## 2. C4 — containers

```mermaid
flowchart LR
    operador["Pessoa<br/>Administrador ou operador"]
    nethub["Container: aplicação NetHub<br/>Python · CLI e TUI no mesmo processo"]
    sqlite[("Container: arquivo SQLite<br/>persistência padrão")]
    nmap["Sistema externo: Nmap"]
    hosts["Sistemas externos: hosts SSH"]

    operador -->|interage pelo terminal| nethub
    nethub -->|lê e grava| sqlite
    nethub -->|descobre hosts| nmap
    nethub -->|executa operações remotas| hosts
```

O container da aplicação também pode selecionar uma família inteiramente em
memória. Nesse modo os cadastros e o histórico são voláteis; SQLite continua
sendo a opção padrão.

## 3. C4 — componentes da aplicação

```mermaid
flowchart LR
    cli["CLI / TUI"] --> facade["FacadeSingletonController"]
    facade --> managers["GerentesController e serviços"]
    facade --> commands["CommandInvoker<br/>comandos de anotação"]
    commands --> annotations["HostAnnotationService"]

    managers --> discovery["DiscoveryService"]
    discovery --> nmap["NmapAdapter"]
    nmap --> builder["HostBuilder"]
    builder --> host["Host"]

    managers --> actions["ActionExecutor"]
    actions --> decorator["OutputLimitedExecutor<br/>Decorator"]
    decorator --> ssh["SshExecutor"]
    actions --> evidence["EvidenceService"]
    evidence --> repository["EvidenceRepository"]
    actions --> events["ActionEventPublisher<br/>Observer"]
    events --> observer["ActionExecutionLogObserver"]

    managers --> factory["RepositoryFactory"]
    factory --> family["MemoryRepositoryFactory<br/>ou SqliteRepositoryFactory"]
    family --> repositories["Repositories"]
    repositories --> repository
    repositories --> storage["SQLite ou memória"]

    classDef builder fill:#fdba74,stroke:#c2410c,color:#111
    classDef observer fill:#67e8f9,stroke:#0e7490,color:#111
    classDef decorator fill:#bef264,stroke:#4d7c0f,color:#111
    classDef factory fill:#fcd34d,stroke:#a16207,color:#111
    class builder builder
    class events,observer observer
    class decorator decorator
    class factory,family,repositories factory
```

## 4. Diagrama de classes final, com cores por padrão

```mermaid
classDiagram
    direction LR

    class Container
    class FacadeSingletonScope
    class FacadeSingletonController {
        <<Global Singleton / Facade>>
    }
    class GerentesController
    class EntityCountService
    class HostAnnotationService
    class AnotacaoHost
    class Host
    class MementoAnotacao

    class Command {
        <<interface>>
        +execute()
    }
    class CommandInvoker {
        +invoke(command) T
    }
    class CreateAnnotationCommand
    class GetAnnotationCommand
    class ListAnnotationsCommand
    class UpdateAnnotationCommand
    class DeleteAnnotationCommand
    class UndoLastAnnotationUpdateCommand

    class RepositoryFactory {
        <<Abstract Factory>>
        +criar() Repositories
    }
    class MemoryRepositoryFactory
    class SqliteRepositoryFactory
    class Repositories {
        <<Product Family>>
    }

    class HostRepository
    class EvidenceRepository
    class UserRepository
    class HostAnnotationRepository
    class UserAccessRepository
    class AnnotationMementoRepository
    class MemoryHostRepository
    class MemoryEvidenceRepository
    class MemoryUserRepository
    class MemoryHostAnnotationRepository
    class MemoryUserAccessRepository
    class MemoryAnnotationMementoRepository
    class SqliteHostRepository
    class SqliteEvidenceRepository
    class SqliteUserRepository
    class SqliteHostAnnotationRepository
    class SqliteUserAccessRepository
    class SqliteAnnotationMementoRepository

    class NmapAdapter
    class SshExecutor
    class LinuxLocalNetworkDetector
    class PythonLoggingAdapter
    class LoggerPort
    class NetworkScannerPort
    class RemoteExecutorPort
    class LocalNetworkDetectorPort
    class HostBuilder {
        +construir() Host
    }
    class OutputLimitedExecutor

    class AccessReportTemplate {
        <<Template Method>>
        +gerar(estatisticas) bytes
    }
    class PlainTextAccessReport
    class HtmlAccessReport
    class PdfAccessReport

    class ActionExecutor
    class ActionEventPublisher
    class ActionObserver
    class ActionExecutionLogObserver
    class ActionExecutedEvent

    Container --> FacadeSingletonScope
    Container --> RepositoryFactory
    FacadeSingletonController --> FacadeSingletonScope : referência fraca ao escopo ativo
    FacadeSingletonScope --> GerentesController : dependências da composição
    FacadeSingletonScope --> EntityCountService
    FacadeSingletonController --> GerentesController : encaminha casos de uso
    FacadeSingletonController --> EntityCountService : delega contagem
    FacadeSingletonController --> CommandInvoker : despacha anotações
    GerentesController --> HostAnnotationService
    CommandInvoker --> Command
    Command <|.. CreateAnnotationCommand
    Command <|.. GetAnnotationCommand
    Command <|.. ListAnnotationsCommand
    Command <|.. UpdateAnnotationCommand
    Command <|.. DeleteAnnotationCommand
    Command <|.. UndoLastAnnotationUpdateCommand
    CreateAnnotationCommand --> HostAnnotationService
    GetAnnotationCommand --> HostAnnotationService
    ListAnnotationsCommand --> HostAnnotationService
    UpdateAnnotationCommand --> HostAnnotationService
    DeleteAnnotationCommand --> HostAnnotationService
    UndoLastAnnotationUpdateCommand --> HostAnnotationService

    RepositoryFactory <|-- MemoryRepositoryFactory
    RepositoryFactory <|-- SqliteRepositoryFactory
    MemoryRepositoryFactory ..> Repositories : cria família
    SqliteRepositoryFactory ..> Repositories : cria família
    Repositories o-- HostRepository
    Repositories o-- EvidenceRepository
    Repositories o-- UserRepository
    Repositories o-- HostAnnotationRepository
    Repositories o-- UserAccessRepository
    Repositories o-- AnnotationMementoRepository
    MemoryHostRepository ..|> HostRepository
    MemoryEvidenceRepository ..|> EvidenceRepository
    MemoryUserRepository ..|> UserRepository
    MemoryHostAnnotationRepository ..|> HostAnnotationRepository
    MemoryUserAccessRepository ..|> UserAccessRepository
    MemoryAnnotationMementoRepository ..|> AnnotationMementoRepository
    SqliteHostRepository ..|> HostRepository
    SqliteEvidenceRepository ..|> EvidenceRepository
    SqliteUserRepository ..|> UserRepository
    SqliteHostAnnotationRepository ..|> HostAnnotationRepository
    SqliteUserAccessRepository ..|> UserAccessRepository
    SqliteAnnotationMementoRepository ..|> AnnotationMementoRepository

    NmapAdapter ..|> NetworkScannerPort
    SshExecutor ..|> RemoteExecutorPort
    LinuxLocalNetworkDetector ..|> LocalNetworkDetectorPort
    PythonLoggingAdapter ..|> LoggerPort
    OutputLimitedExecutor ..|> RemoteExecutorPort
    OutputLimitedExecutor --> RemoteExecutorPort : decora
    OutputLimitedExecutor --> SshExecutor : envolve
    NmapAdapter --> HostBuilder : constrói resultado
    HostBuilder ..> Host : cria

    AccessReportTemplate <|-- PlainTextAccessReport
    AccessReportTemplate <|-- HtmlAccessReport
    AccessReportTemplate <|-- PdfAccessReport

    HostAnnotationService --> AnnotationMementoRepository : guarda snapshot
    AnotacaoHost ..> MementoAnotacao : cria e restaura
    SqliteAnnotationMementoRepository --> MementoAnotacao : persiste
    MemoryAnnotationMementoRepository --> MementoAnotacao : mantém em memória

    ActionExecutor --> ActionEventPublisher : publica após auditoria
    ActionEventPublisher --> ActionObserver : notifica
    ActionObserver <|.. ActionExecutionLogObserver
    ActionEventPublisher ..> ActionExecutedEvent

    classDef singleton fill:#c4b5fd,stroke:#6d28d9,color:#111;
    classDef facade fill:#93c5fd,stroke:#1d4ed8,color:#111;
    classDef repository fill:#86efac,stroke:#15803d,color:#111;
    classDef abstractFactory fill:#fcd34d,stroke:#a16207,color:#111;
    classDef adapter fill:#fca5a5,stroke:#b91c1c,color:#111;
    classDef templateMethod fill:#d8b4fe,stroke:#7e22ce,color:#111;
    classDef command fill:#f9a8d4,stroke:#be185d,color:#111;
    classDef memento fill:#cbd5e1,stroke:#475569,color:#111;
    classDef builder fill:#fdba74,stroke:#c2410c,color:#111;
    classDef observer fill:#67e8f9,stroke:#0e7490,color:#111;
    classDef decorator fill:#bef264,stroke:#4d7c0f,color:#111;

    cssClass "FacadeSingletonScope,FacadeSingletonController" singleton;
    cssClass "GerentesController,EntityCountService" facade;
    cssClass "HostRepository,EvidenceRepository,UserRepository,HostAnnotationRepository,UserAccessRepository,MemoryHostRepository,MemoryEvidenceRepository,MemoryUserRepository,MemoryHostAnnotationRepository,MemoryUserAccessRepository,SqliteHostRepository,SqliteEvidenceRepository,SqliteUserRepository,SqliteHostAnnotationRepository,SqliteUserAccessRepository" repository;
    cssClass "RepositoryFactory,MemoryRepositoryFactory,SqliteRepositoryFactory,Repositories" abstractFactory;
    cssClass "NmapAdapter,SshExecutor,LinuxLocalNetworkDetector,PythonLoggingAdapter" adapter;
    cssClass "AccessReportTemplate,PlainTextAccessReport,HtmlAccessReport,PdfAccessReport" templateMethod;
    cssClass "Command,CommandInvoker,CreateAnnotationCommand,GetAnnotationCommand,ListAnnotationsCommand,UpdateAnnotationCommand,DeleteAnnotationCommand,UndoLastAnnotationUpdateCommand" command;
    cssClass "MementoAnotacao,AnnotationMementoRepository,SqliteAnnotationMementoRepository,MemoryAnnotationMementoRepository" memento;
    cssClass "HostBuilder" builder;
    cssClass "ActionEventPublisher,ActionObserver,ActionExecutionLogObserver,ActionExecutedEvent" observer;
    cssClass "OutputLimitedExecutor" decorator;
```

## 5. Padrões: classes participantes e objetivo

### Singleton global · `#c4b5fd`

**Classes:** `FacadeSingletonScope`, `FacadeSingletonController`.

**Objetivo:** garantir uma única instância de `FacadeSingletonController` por
processo. Ela referencia fracamente o escopo da composição ativa e delega as
operações aos gerentes daquele container; fechar o container remove o vínculo.
O modo de execução suporta uma composição ativa por vez.

### Facade · `#93c5fd`

**Classes:** `FacadeSingletonController`, `GerentesController`,
`EntityCountService`, `CommandInvoker`.

**Objetivo:** oferecer à apresentação um ponto único para CRUD de anotações,
contagem de entidades e encaminhamento dos comandos, sem exigir acesso direto a
cada serviço.

### Repository · `#86efac`

**Classes:** `HostRepository`, `EvidenceRepository`, `UserRepository`,
`HostAnnotationRepository`, `UserAccessRepository`, `AnnotationMementoRepository`;
suas implementações `Memory*Repository` e `Sqlite*Repository`.

**Objetivo:** manter as regras e serviços independentes da tecnologia de
persistência e possibilitar a troca da família completa.

### Abstract Factory · `#fcd34d`

**Classes:** `RepositoryFactory`, `MemoryRepositoryFactory`,
`SqliteRepositoryFactory`, `Repositories`.

**Objetivo:** criar famílias completas e compatíveis de repositórios. A escolha
ocorre na raiz de composição; SQLite é o padrão e memória é volátil.

### Adapter · `#fca5a5`

**Classes:** `NmapAdapter`, `SshExecutor`, `LinuxLocalNetworkDetector`,
`PythonLoggingAdapter`, com as portas `NetworkScannerPort`,
`RemoteExecutorPort`, `LocalNetworkDetectorPort` e `LoggerPort`.

**Objetivo:** traduzir APIs de ferramentas e do sistema operacional para os
contratos usados pela aplicação.

### Template Method · `#d8b4fe`

**Classes:** `AccessReportTemplate`, `PlainTextAccessReport`,
`HtmlAccessReport`, `PdfAccessReport`.

**Objetivo:** manter as etapas de consulta e geração de estatísticas iguais nos
três formatos, deixando cada relatório definir sua apresentação.

### Command · `#f9a8d4`

**Classes:** `Command`, `CommandInvoker`, `CreateAnnotationCommand`,
`GetAnnotationCommand`, `ListAnnotationsCommand`, `UpdateAnnotationCommand`,
`DeleteAnnotationCommand`, `UndoLastAnnotationUpdateCommand`,
`FacadeSingletonController`, `HostAnnotationService`.

**Objetivo:** encapsular cada operação de anotação como um pedido executável e
encaminhá-lo pela fachada e pelo invoker.

### Memento · `#cbd5e1`

**Classes:** `AnotacaoHost`, `MementoAnotacao`, `HostAnnotationService`,
`AnnotationMementoRepository`, `SqliteAnnotationMementoRepository`,
`MemoryAnnotationMementoRepository`.

**Objetivo:** capturar o estado anterior à atualização válida mais recente e
permitir exatamente um desfazer. SQLite conserva o snapshot entre execuções.

### Builder · `#fdba74`

**Classes:** `HostBuilder`, `NmapAdapter`, `Host`.

**Objetivo:** montar `Host` com hostname, porta SSH, portas descobertas e outros
campos opcionais sem fazer o domínio depender da estrutura XML do Nmap.

### Observer · `#67e8f9`

**Classes:** `ActionEventPublisher`, `ActionObserver`, `ActionExecutedEvent`,
`ActionExecutionLogObserver`, `ActionExecutor`.

**Objetivo:** permitir que componentes reajam a sucesso, falha ou cancelamento
depois que a evidência foi salva. Uma falha de observador não altera o resultado
nem remove a evidência.

### Decorator · `#bef264`

**Classes:** `OutputLimitedExecutor`, `RemoteExecutorPort`, `SshExecutor`.

**Objetivo:** acrescentar o limite de 65.536 caracteres a `stdout` e `stderr`
sem mudar a porta ou o executor remoto envolvido.

## 6. Limites e pendências de escopo

`Usuario` tem cadastro e listagem, sem atualização ou exclusão. RF20–RF28
continuam sem definições correspondentes no repositório. Esses pontos não foram
preenchidos por suposição nesta atualização de arquitetura.
