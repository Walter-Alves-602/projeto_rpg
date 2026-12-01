"""Adaptador de saída: magias a partir de `spells_data.py`."""
from typing import List, Optional

from src.domain.models import Magia
from src.domain.ports import MagiaRepositoryPort
from src.infrastructure.adapters.data_files.spells_data import _SPELLS_DATA


def _para_magia(nome: str, dados: dict) -> Magia:
    """Traduz o formato do arquivo de dados para a entidade (ex.: o bloco de níveis superiores vira texto)."""
    superiores = dados.get("detalhes_em_niveis_superiores")
    return Magia(
        nome=nome,
        nivel=dados["nivel"],
        escola=dados.get("escola", ""),
        tempo_conjuracao=dados.get("tempo_conjuracao", ""),
        alcance=dados.get("alcance", ""),
        componentes=dados.get("componentes", []),
        duracao=dados.get("duracao", ""),
        descricao=dados.get("descricao", ""),
        classes=dados.get("classes", []),
        em_niveis_superiores=superiores.get("regra") if isinstance(superiores, dict) else superiores,
    )


class MagiasFileAdapter(MagiaRepositoryPort):
    """Adaptador de saída: catálogo de magias a partir dos dados estáticos (`spells_data.py`)."""

    def buscar_por_nome(self, nome: str) -> Optional[Magia]:
        dados = _SPELLS_DATA.get(nome)
        return _para_magia(nome, dados) if dados else None

    def listar(self, classe: Optional[str] = None, nivel: Optional[int] = None) -> List[Magia]:
        magias = (_para_magia(nome, dados) for nome, dados in _SPELLS_DATA.items())
        return sorted(
            (m for m in magias if (classe is None or classe in m.classes) and (nivel is None or m.nivel == nivel)),
            key=lambda m: (m.nivel, m.nome),
        )
