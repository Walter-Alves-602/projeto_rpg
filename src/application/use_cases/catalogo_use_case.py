"""Caso de uso de consulta aos dados de referência das regras."""
from typing import List, Optional

from src.domain.exceptions import RecursoNaoEncontrado
from src.domain.models import Classe, Magia, Pericia, Raca
from src.domain.ports import ClasseRepositoryPort, MagiaRepositoryPort, PericiaRepositoryPort, RacaRepositoryPort


class CatalogoUseCase:
    """
    Consulta os dados de referência das regras (raças, classes, perícias e magias).
    Usado pelo app para montar as telas de criação de personagem e de escolha de magias.
    """

    def __init__(
        self,
        raca_repository: RacaRepositoryPort,
        classe_repository: ClasseRepositoryPort,
        pericia_repository: PericiaRepositoryPort,
        magia_repository: MagiaRepositoryPort,
    ):
        self._racas = raca_repository
        self._classes = classe_repository
        self._pericias = pericia_repository
        self._magias = magia_repository

    def listar_racas(self) -> List[Raca]:
        return self._racas.listar()

    def listar_classes(self) -> List[Classe]:
        return self._classes.listar()

    def obter_classe(self, nome: str) -> Classe:
        classe = self._classes.buscar_por_nome(nome)
        if not classe:
            raise RecursoNaoEncontrado("Classe não encontrada.")
        return classe

    def listar_pericias(self) -> List[Pericia]:
        return sorted(self._pericias.listar(), key=lambda p: p.nome)

    def listar_magias(self, classe: Optional[str] = None, nivel: Optional[int] = None) -> List[Magia]:
        return self._magias.listar(classe=classe, nivel=nivel)

    def obter_magia(self, nome: str) -> Magia:
        magia = self._magias.buscar_por_nome(nome)
        if not magia:
            raise RecursoNaoEncontrado("Magia não encontrada.")
        return magia
