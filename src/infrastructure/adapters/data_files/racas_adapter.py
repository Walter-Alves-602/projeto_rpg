"""Adaptador de saída: raças a partir de `racas_data.py`."""
from typing import List, Optional

from src.domain.models import Raca
from src.domain.ports import RacaRepositoryPort
from src.infrastructure.adapters.data_files.racas_data import _RACA_DATA


def _para_raca(nome: str, dados: dict) -> Raca:
    return Raca(
        nome=nome,
        bonus_atributos=dados.get("atributos", {}),
        deslocamento=float(dados.get("deslocamento", 9)),
        linguas=dados.get("linguas", []),
        habilidades_raciais=dados.get("habilidades_raciais", []),
    )


class RacaFileAdapter(RacaRepositoryPort):
    """Adaptador de saída: lê as raças dos dados estáticos e devolve entidades de domínio."""

    def buscar_por_nome(self, nome: str) -> Optional[Raca]:
        dados = _RACA_DATA.get(nome)
        return _para_raca(nome, dados) if dados else None

    def listar(self) -> List[Raca]:
        return [_para_raca(nome, dados) for nome, dados in _RACA_DATA.items()]
