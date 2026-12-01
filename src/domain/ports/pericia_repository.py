from abc import ABC, abstractmethod
from typing import Dict


class PericiaRepositoryPort(ABC):
    @abstractmethod
    def get_all(self) -> Dict[str, str]:
        """
        Retorna todas as perícias e o atributo de cada uma, com o atributo
        na mesma chave usada no modelo Personagem (ex.: {"Acrobacia": "destreza"}).
        """
        ...
