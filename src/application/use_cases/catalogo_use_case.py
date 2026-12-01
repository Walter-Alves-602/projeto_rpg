from typing import List

from src.domain.exceptions import RecursoNaoEncontrado
from src.domain.models import Classe, Pericia, Raca
from src.domain.ports import ClasseRepositoryPort, PericiaRepositoryPort, RacaRepositoryPort


class CatalogoUseCase:
    """Consulta os dados de referência das regras (raças, classes e perícias)."""

    def __init__(
        self,
        raca_repository: RacaRepositoryPort,
        classe_repository: ClasseRepositoryPort,
        pericia_repository: PericiaRepositoryPort,
    ):
        self._racas = raca_repository
        self._classes = classe_repository
        self._pericias = pericia_repository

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
