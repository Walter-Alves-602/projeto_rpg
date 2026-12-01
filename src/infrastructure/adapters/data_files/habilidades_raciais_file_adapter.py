from typing import Optional

from src.domain.ports import HabilidadesRaciaisRepositoryPort
from src.infrastructure.adapters.data_files.habilidades_raciais_data import HABILIDADES_RACIAIS_DATA


class HabilidadesRaciaisFileAdapter(HabilidadesRaciaisRepositoryPort):
    def buscar_descricao(self, nome_habilidade: str) -> Optional[str]:
        return HABILIDADES_RACIAIS_DATA.get(nome_habilidade)
