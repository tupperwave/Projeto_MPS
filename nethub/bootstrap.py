"""Raiz de composição: monta o grafo de dependências (injeção manual)."""
from __future__ import annotations

import os
import sqlite3
import logging

from dataclasses import dataclass, field
from pathlib import Path
from weakref import finalize

from nethub.application.access_report import UserAccessReportService
from .application.action_observers import (
    ActionEventPublisher,
    ActionExecutionLogObserver,
)
from .application.action_executor import ActionExecutor
from .application.action_registry import (
    ActionRegistry,
    ContextMenuService,
    registro_padrao,
)
from .application.annotation_service import HostAnnotationService
from .application.capability_detector import CapabilityDetector
from .application.discovery_service import DiscoveryService
from .application.entity_count_service import EntityCountService
from .application.evidence_service import EvidenceService, HistoryService
from .application.facade_controller import (
    FacadeSingletonController,
    FacadeSingletonScope,
    GerentesController,
)
from .application.inventory_service import InventoryService
from .application.user_service import UserService
from .domain.errors import FalhaBancoDados
from .domain.ports import (
    LocalNetworkDetectorPort,
    NetworkScannerPort,
    RemoteExecutorPort,
)
from .infrastructure.local_network_detector import LinuxLocalNetworkDetector
from .infrastructure.nmap_adapter import NmapAdapter
from .infrastructure.output_limited_executor import OutputLimitedExecutor
from .infrastructure.repository_factory import selecionar_fabrica
from .infrastructure.sqlite_db import SqliteDatabase
from .infrastructure.ssh_adapter import SshExecutor
from .infrastructure.logging_adapter import PythonLoggingAdapter


@dataclass
class Container:
    banco: SqliteDatabase | None
    registro: ActionRegistry
    inventario: InventoryService
    descoberta: DiscoveryService
    menu: ContextMenuService
    executor: ActionExecutor
    eventos_acoes: ActionEventPublisher
    evidencias: EvidenceService
    historico: HistoryService
    usuarios: UserService
    anotacoes: HostAnnotationService
    gerentes: GerentesController
    contador_entidades: EntityCountService
    facade_scope: FacadeSingletonScope
    facade: FacadeSingletonController
    relatorios_acesso: UserAccessReportService
    rede_local: LocalNetworkDetectorPort
    _finalizador: finalize = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.banco is not None:
            self._finalizador = finalize(self, self.banco.fechar)
        else:
            self._finalizador = finalize(self, lambda: None)

    def fechar(self) -> None:
        """Fecha os recursos que pertencem a esta composição."""
        FacadeSingletonController.liberar(self.facade_scope)
        self._finalizador()


def caminho_padrao_db() -> Path:
    return Path(os.environ.get("NETHUB_DB") or Path.home() / ".nethub" / "nethub.db")


def criar_container(
    caminho_db: str | Path | None = None,
    usuario: str | None = None,
    identidade: str | None = None,
    scanner: NetworkScannerPort | None = None,
    remoto: RemoteExecutorPort | None = None,
    persistencia_usuarios: str | None = None,
    familia_repositorios: str = "sqlite",
) -> Container:
    # O argumento antigo é aceito como alias de seleção da família completa.
    familia = persistencia_usuarios or familia_repositorios
    banco: SqliteDatabase | None = None
    if familia == "sqlite":
        try:
            banco = SqliteDatabase(caminho_db or caminho_padrao_db())
        except (OSError, sqlite3.Error) as exc:
            raise FalhaBancoDados(
                "Não foi possível abrir ou inicializar o banco SQLite."
            ) from exc
    elif familia != "memoria":
        raise ValueError("Família de repositórios deve ser 'memoria' ou 'sqlite'.")

    repositorios = selecionar_fabrica(familia, banco).criar()
    rede_local = LinuxLocalNetworkDetector()
    registro = registro_padrao()

    # Serviços de aplicação
    evidencias = EvidenceService(repositorios.evidencias)
    historico = HistoryService(repositorios.evidencias)
    inventario = InventoryService(repositorios.hosts, CapabilityDetector())
    descoberta = DiscoveryService(scanner or NmapAdapter(), inventario, evidencias)
    relatorios_acesso = UserAccessReportService(repositorios.acessos)
    menu = ContextMenuService(registro)
    logger = PythonLoggingAdapter(logging.getLogger("nethub"))
    eventos_acoes = ActionEventPublisher(
        (ActionExecutionLogObserver(logger),), logger=logger
    )
    executor_remoto = OutputLimitedExecutor(
        remoto or SshExecutor(usuario=usuario, identidade=identidade)
    )
    executor = ActionExecutor(executor_remoto, evidencias, eventos=eventos_acoes)

    usuarios = UserService(
        repositorios.usuarios,
        repositorios.acessos,
        logger,
    )
    anotacoes = HostAnnotationService(
        repositorios.anotacoes,
        repositorios.hosts,
        repositorios.mementos_anotacao,
    )
    contador_entidades = EntityCountService(
        (
            repositorios.hosts,
            repositorios.usuarios,
            repositorios.anotacoes,
        )
    )

    # Controladores e fachada
    gerentes = GerentesController(
        inventario,
        descoberta,
        menu,
        executor,
        evidencias,
        historico,
        usuarios,
        anotacoes,
    )
    facade_scope = FacadeSingletonScope()
    facade = FacadeSingletonController(facade_scope, gerentes, contador_entidades)

    return Container(
        banco=banco,
        registro=registro,
        inventario=inventario,
        descoberta=descoberta,
        menu=menu,
        executor=executor,
        eventos_acoes=eventos_acoes,
        evidencias=evidencias,
        historico=historico,
        relatorios_acesso=relatorios_acesso,
        usuarios=usuarios,
        anotacoes=anotacoes,
        gerentes=gerentes,
        contador_entidades=contador_entidades,
        facade_scope=facade_scope,
        facade=facade,
        rede_local=rede_local,
    )


