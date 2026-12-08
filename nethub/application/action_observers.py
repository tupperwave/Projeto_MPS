"""Observer para notificações de ações já registradas no histórico."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from ..domain.enums import NivelRisco
from ..domain.models import Evidencia, ResultadoExecucao
from ..domain.ports import LoggerPort


@dataclass(frozen=True)
class ActionExecutedEvent:
    acao_id: str
    nome_acao: str
    host_ip: str
    risco: NivelRisco
    resultado: ResultadoExecucao
    evidencia: Evidencia


class ActionObserver(ABC):
    """Contrato dos componentes interessados no término de uma ação."""

    @abstractmethod
    def on_action_executed(self, evento: ActionExecutedEvent) -> None: ...


class ActionExecutionLogObserver(ActionObserver):
    """Registra um resumo sem incluir comando nem credenciais."""

    def __init__(self, logger: LoggerPort) -> None:
        self._logger = logger

    def on_action_executed(self, evento: ActionExecutedEvent) -> None:
        self._logger.info(
            "Ação remota finalizada",
            acao=evento.acao_id,
            host=evento.host_ip,
            status=evento.resultado.status.value,
            evidencia_id=evento.evidencia.id,
        )


class ActionEventPublisher:
    """Inscreve observadores e publica eventos sem comprometer a ação concluída."""

    def __init__(
        self,
        observadores: Iterable[ActionObserver] = (),
        logger: LoggerPort | None = None,
    ) -> None:
        self._observadores = list(observadores)
        self._logger = logger
        self._falhas: list[tuple[ActionObserver, Exception]] = []

    @property
    def falhas(self) -> tuple[tuple[ActionObserver, Exception], ...]:
        return tuple(self._falhas)

    def inscrever(self, observador: ActionObserver) -> None:
        if observador not in self._observadores:
            self._observadores.append(observador)

    def remover(self, observador: ActionObserver) -> bool:
        try:
            self._observadores.remove(observador)
        except ValueError:
            return False
        return True

    def publicar(self, evento: ActionExecutedEvent) -> None:
        for observador in tuple(self._observadores):
            try:
                observador.on_action_executed(evento)
            except Exception as exc:
                self._falhas.append((observador, exc))
                if self._logger is not None:
                    self._logger.warning(
                        "Falha ao notificar observador de ação",
                        observador=type(observador).__name__,
                        erro=type(exc).__name__,
                    )
