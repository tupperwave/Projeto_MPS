import unittest
from datetime import datetime, timezone
from unittest.mock import Mock

from nethub.domain.annotations import MementoAnotacao
from nethub.domain.models import AcessoUsuario
from nethub.infrastructure.memory_repositories import (
    MemoryAnnotationMementoRepository,
    MemoryEvidenceRepository,
    MemoryHostAnnotationRepository,
    MemoryHostRepository,
    MemoryUserAccessRepository,
)
from nethub.infrastructure.memory_user_repository import MemoryUserRepository
from nethub.infrastructure.repository_factory import (
    MemoryRepositoryFactory,
    RepositoryFactory,
    SqliteRepositoryFactory,
    selecionar_fabrica,
)
from nethub.infrastructure.sqlite_db import SqliteDatabase
from nethub.infrastructure.sqlite_repositories import (
    SqliteAnnotationMementoRepository,
    SqliteEvidenceRepository,
    SqliteHostAnnotationRepository,
    SqliteHostRepository,
    SqliteUserAccessRepository,
    SqliteUserRepository,
)


class TestRepositoryFactory(unittest.TestCase):
    def setUp(self) -> None:
        self.banco = Mock(spec=SqliteDatabase)

    def test_fabrica_abstrata_nao_pode_ser_instanciada(self) -> None:
        with self.assertRaises(TypeError):
            RepositoryFactory()

    def test_fabrica_sqlite_monta_todos_os_repositorios_da_familia(self) -> None:
        repos = SqliteRepositoryFactory(self.banco).criar()

        self.assertIsInstance(repos.hosts, SqliteHostRepository)
        self.assertIsInstance(repos.evidencias, SqliteEvidenceRepository)
        self.assertIsInstance(repos.usuarios, SqliteUserRepository)
        self.assertIsInstance(repos.anotacoes, SqliteHostAnnotationRepository)
        self.assertIsInstance(repos.acessos, SqliteUserAccessRepository)
        self.assertIsInstance(repos.mementos_anotacao, SqliteAnnotationMementoRepository)

    def test_fabrica_memoria_monta_todos_os_repositorios_da_familia(self) -> None:
        repos = MemoryRepositoryFactory().criar()

        self.assertIsInstance(repos.hosts, MemoryHostRepository)
        self.assertIsInstance(repos.evidencias, MemoryEvidenceRepository)
        self.assertIsInstance(repos.usuarios, MemoryUserRepository)
        self.assertIsInstance(repos.anotacoes, MemoryHostAnnotationRepository)
        self.assertIsInstance(repos.acessos, MemoryUserAccessRepository)
        self.assertIsInstance(repos.mementos_anotacao, MemoryAnnotationMementoRepository)

    def test_selecao_rejeita_familia_desconhecida(self) -> None:
        with self.assertRaisesRegex(ValueError, "Família de repositórios"):
            selecionar_fabrica("invalida", self.banco)

    def test_selecao_sqlite_exige_banco(self) -> None:
        with self.assertRaisesRegex(ValueError, "exige uma conexão"):
            selecionar_fabrica("sqlite")

    def test_repositorios_em_memoria_implementam_acessos_e_memento(self) -> None:
        repos = MemoryRepositoryFactory().criar()
        agora = datetime.now(timezone.utc)
        repos.acessos.registrar(AcessoUsuario("ana", agora, True))
        repos.acessos.registrar(AcessoUsuario("ana", agora, False))
        estatistica = repos.acessos.estatisticas()[0]
        self.assertEqual((estatistica.total, estatistica.sucessos, estatistica.falhas), (2, 1, 1))

        snapshot = MementoAnotacao(7, "antes", agora)
        repos.mementos_anotacao.salvar(snapshot)
        self.assertEqual(repos.mementos_anotacao.obter_ultimo(), snapshot)
        repos.mementos_anotacao.limpar()
        self.assertIsNone(repos.mementos_anotacao.obter_ultimo())
