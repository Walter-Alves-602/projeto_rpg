from abc import ABC, abstractmethod


class HashSenhaPort(ABC):
    """Gera e confere hashes de senha. O algoritmo (bcrypt, argon2...) é um detalhe do adaptador."""

    @abstractmethod
    def gerar_hash(self, senha: str) -> str:
        ...

    @abstractmethod
    def verificar(self, senha: str, hash_senha: str) -> bool:
        ...
