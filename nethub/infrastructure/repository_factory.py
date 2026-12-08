"""Abstract Factory das famílias de repositórios da infraestrutura."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..domain.ports import (
    AnnotationMementoRepository,
    EvidenceRepository,
    HostAnnotationRepository,
    HostRepository,
    UserAccessRepository,
    UserRepository,
)
from .memory_repositories import (
    MemoryAnnotationMementoRepository,
    MemoryEvidenceRepository,
    MemoryHostAnnotationRepository,
    MemoryHostRepository,
    MemoryUserAccessRepository,
)
from .memory_user_repository import MemoryUserRepository
from .sqlite_db import SqliteDatabase
from .sqlite_repositories import (
    SqliteAnnotationMementoRepository,
    SqliteEvidenceRepository,
    SqliteHostAnnotationRepository,
    SqliteHostRepository,
    SqliteUserAccessRepository,
    SqliteUserRepository,
)


@dataclass(frozen=True)
class Repositories:
    """Família de contratos de persistência usada pela aplicação."""

    hosts: HostRepository
    evidencias: EvidenceRepository
    usuarios: UserRepository
    anotacoes: HostAnnotationRepository
    acessos: UserAccessRepository
    mementos_anotacao: AnnotationMementoRepository


class RepositoryFactory(ABC):
    """Contrato Abstract Factory para criar uma família completa."""

    @abstractmethod
    def criar_hosts(self) -> HostRepository: ...

    @abstractmethod
    def criar_evidencias(self) -> EvidenceRepository: ...

    @abstractmethod
    def criar_usuarios(self) -> UserRepository: ...

    @abstractmethod
    def criar_anotacoes(self) -> HostAnnotationRepository: ...

    @abstractmethod
    def criar_acessos(self) -> UserAccessRepository: ...

    @abstractmethod
    def criar_mementos_anotacao(self) -> AnnotationMementoRepository: ...

    def criar(self) -> Repositories:
        return Repositories(
            hosts=self.criar_hosts(),
            evidencias=self.criar_evidencias(),
            usuarios=self.criar_usuarios(),
            anotacoes=self.criar_anotacoes(),
            acessos=self.criar_acessos(),
            mementos_anotacao=self.criar_mementos_anotacao(),
        )


class MemoryRepositoryFactory(RepositoryFactory):
    """Cria todos os repositórios em memória volátil."""

    def criar_hosts(self) -> HostRepository:
        return MemoryHostRepository()

    def criar_evidencias(self) -> EvidenceRepository:
        return MemoryEvidenceRepository()

    def criar_usuarios(self) -> UserRepository:
        return MemoryUserRepository()

    def criar_anotacoes(self) -> HostAnnotationRepository:
        return MemoryHostAnnotationRepository()

    def criar_acessos(self) -> UserAccessRepository:
        return MemoryUserAccessRepository()

    def criar_mementos_anotacao(self) -> AnnotationMementoRepository:
        return MemoryAnnotationMementoRepository()


class SqliteRepositoryFactory(RepositoryFactory):
    """Cria todos os repositórios persistentes sobre a mesma conexão SQLite."""

    def __init__(self, banco: SqliteDatabase) -> None:
        self._banco = banco

    def criar_hosts(self) -> HostRepository:
        return SqliteHostRepository(self._banco)

    def criar_evidencias(self) -> EvidenceRepository:
        return SqliteEvidenceRepository(self._banco)

    def criar_usuarios(self) -> UserRepository:
        return SqliteUserRepository(self._banco)

    def criar_anotacoes(self) -> HostAnnotationRepository:
        return SqliteHostAnnotationRepository(self._banco)

    def criar_acessos(self) -> UserAccessRepository:
        return SqliteUserAccessRepository(self._banco)

    def criar_mementos_anotacao(self) -> AnnotationMementoRepository:
        return SqliteAnnotationMementoRepository(self._banco)


def selecionar_fabrica(familia: str, banco: SqliteDatabase | None = None) -> RepositoryFactory:
    """Seleciona uma família completa na raiz de composição."""
    if familia == "memoria":
        return MemoryRepositoryFactory()
    if familia == "sqlite":
        if banco is None:
            raise ValueError("A família SQLite exige uma conexão com o banco.")
        return SqliteRepositoryFactory(banco)
    raise ValueError("Família de repositórios deve ser 'memoria' ou 'sqlite'.")
