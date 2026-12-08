"""Fachada única dos gerentes, Singleton global vinculado ao container ativo."""
from __future__ import annotations

from dataclasses import dataclass
from threading import RLock
from typing import TYPE_CHECKING, ClassVar
from weakref import ReferenceType, ref

from .commands import (
    CommandInvoker,
    CreateAnnotationCommand,
    DeleteAnnotationCommand,
    GetAnnotationCommand,
    ListAnnotationsCommand,
    UndoLastAnnotationUpdateCommand,
    UpdateAnnotationCommand,
)
from .entity_count_service import EntityCountService

if TYPE_CHECKING:
    from ..domain.annotations import AnotacaoHost
    from .action_executor import ActionExecutor
    from .action_registry import ContextMenuService
    from .annotation_service import HostAnnotationService
    from .discovery_service import DiscoveryService
    from .evidence_service import EvidenceService, HistoryService
    from .inventory_service import InventoryService
    from .user_service import UserService


class FacadeSingletonScope:
    """Dependências da única composição ativa, sem reter uma fachada própria."""

    def __init__(self) -> None:
        self.gerentes: GerentesController | None = None
        self.contador: EntityCountService | None = None

    def vincular(
        self,
        gerentes: "GerentesController",
        contador: EntityCountService,
    ) -> None:
        if self.gerentes is None:
            self.gerentes = gerentes
            self.contador = contador


@dataclass(frozen=True)
class GerentesController:
    inventario: InventoryService
    descoberta: DiscoveryService
    menu: ContextMenuService
    executor: ActionExecutor
    evidencias: EvidenceService
    historico: HistoryService
    usuarios: UserService
    anotacoes: HostAnnotationService


class FacadeSingletonController:
    """Fachada global; cada nova composição liga o mesmo objeto ao seu escopo."""

    _instance: ClassVar["FacadeSingletonController | None"] = None
    _lock = RLock()

    def __new__(
        cls,
        escopo: FacadeSingletonScope,
        gerentes: GerentesController,
        contador: EntityCountService,
    ) -> "FacadeSingletonController":
        del escopo, gerentes, contador
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance

    def __init__(
        self,
        escopo: FacadeSingletonScope,
        gerentes: GerentesController,
        contador: EntityCountService,
    ) -> None:
        with self._lock:
            if not getattr(self, "_inicializada", False):
                self._command_invoker = CommandInvoker()
                self._escopo_ref: ReferenceType[FacadeSingletonScope] | None = None
                self._inicializada = True
            escopo.vincular(gerentes, contador)
            self._escopo_ref = ref(escopo)

    @classmethod
    def liberar(cls, escopo: FacadeSingletonScope) -> None:
        """Desvincula somente se o container encerrado ainda for o ativo."""
        with cls._lock:
            instancia = cls._instance
            if instancia is not None and instancia._escopo_ref is not None:
                if instancia._escopo_ref() is escopo:
                    instancia._escopo_ref = None

    @property
    def gerentes(self) -> GerentesController:
        escopo = self._escopo_ref() if self._escopo_ref is not None else None
        if escopo is None or escopo.gerentes is None:
            raise RuntimeError("A fachada não está vinculada a uma composição ativa.")
        return escopo.gerentes

    @property
    def _contador(self) -> EntityCountService:
        escopo = self._escopo_ref() if self._escopo_ref is not None else None
        if escopo is None or escopo.contador is None:
            raise RuntimeError("A fachada não está vinculada a uma composição ativa.")
        return escopo.contador

    def quantidade_entidades_cadastradas(self) -> int:
        return self._contador.quantidade_entidades_cadastradas()

    def criar_anotacao(self, host_ip: str, conteudo: str) -> AnotacaoHost:
        return self._command_invoker.invoke(
            CreateAnnotationCommand(self.gerentes.anotacoes, host_ip, conteudo)
        )

    def obter_anotacao(self, id_: int) -> AnotacaoHost:
        return self._command_invoker.invoke(
            GetAnnotationCommand(self.gerentes.anotacoes, id_)
        )

    def listar_anotacoes(self, host_ip: str | None = None) -> list[AnotacaoHost]:
        return self._command_invoker.invoke(
            ListAnnotationsCommand(self.gerentes.anotacoes, host_ip)
        )

    def atualizar_anotacao(self, id_: int, conteudo: str) -> AnotacaoHost:
        return self._command_invoker.invoke(
            UpdateAnnotationCommand(self.gerentes.anotacoes, id_, conteudo)
        )

    def excluir_anotacao(self, id_: int) -> bool:
        return self._command_invoker.invoke(
            DeleteAnnotationCommand(self.gerentes.anotacoes, id_)
        )

    def desfazer_ultima_atualizacao_anotacao(self) -> AnotacaoHost:
        return self._command_invoker.invoke(
            UndoLastAnnotationUpdateCommand(self.gerentes.anotacoes)
        )
