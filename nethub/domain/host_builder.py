"""Builder para montar hosts a partir de fontes com campos opcionais."""
from __future__ import annotations

from datetime import datetime

from .enums import StatusCapacidade, TipoCapacidade
from .models import Capacidade, Host, PortaServico


class HostBuilder:
    def __init__(self, ip: str) -> None:
        self._ip = ip
        self._hostname = ""
        self._porta_ssh = 22
        self._portas: list[PortaServico] = []
        self._capacidades: list[Capacidade] = []
        self._tags: set[str] = set()
        self._primeira_descoberta: datetime | None = None
        self._ultima_descoberta: datetime | None = None

    def com_hostname(self, hostname: str | None) -> "HostBuilder":
        self._hostname = hostname or ""
        return self

    def com_porta_ssh(self, porta: int) -> "HostBuilder":
        self._porta_ssh = porta
        return self

    def adicionar_porta(self, porta: PortaServico) -> "HostBuilder":
        self._portas.append(porta)
        return self

    def adicionar_capacidade(
        self,
        tipo: TipoCapacidade,
        status: StatusCapacidade = StatusCapacidade.DESCONHECIDA,
        verificada_em: datetime | None = None,
    ) -> "HostBuilder":
        self._capacidades.append(Capacidade(tipo, status, verificada_em))
        return self

    def adicionar_tag(self, tag: str) -> "HostBuilder":
        self._tags.add(tag)
        return self

    def com_datas_descoberta(
        self,
        primeira: datetime | None = None,
        ultima: datetime | None = None,
    ) -> "HostBuilder":
        self._primeira_descoberta = primeira
        self._ultima_descoberta = ultima
        return self

    def construir(self) -> Host:
        return Host(
            ip=self._ip,
            hostname=self._hostname,
            porta_ssh=self._porta_ssh,
            portas=list(self._portas),
            capacidades=list(self._capacidades),
            tags=set(self._tags),
            primeira_descoberta=self._primeira_descoberta,
            ultima_descoberta=self._ultima_descoberta,
        )
