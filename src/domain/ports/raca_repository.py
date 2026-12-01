from abc import ABC, abstractmethod


class RacaRepositoryPort(ABC):
    @abstractmethod
    def get_raca(self, nome_raca: str) -> dict:
        """
        Retorna os dados de uma raça específica.
        """
        pass

    @abstractmethod
    def get_all_raca_names(self) -> list:
        """Retorna os nomes de todas as raças disponíveis."""
        pass
