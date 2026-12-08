"""Decorator que limita as saídas recebidas de qualquer executor remoto."""
from __future__ import annotations

from dataclasses import replace

from ..domain.models import Host, ResultadoExecucao, truncar
from ..domain.ports import RemoteExecutorPort


class OutputLimitedExecutor(RemoteExecutorPort):
    """Aplica o limite de saída do domínio sem depender do adaptador SSH usado."""

    def __init__(self, executor: RemoteExecutorPort) -> None:
        self._executor = executor

    def executar(self, host: Host, comando: str, timeout_s: float) -> ResultadoExecucao:
        resultado = self._executor.executar(host, comando, timeout_s)
        return replace(
            resultado,
            stdout=truncar(resultado.stdout),
            stderr=truncar(resultado.stderr),
        )
