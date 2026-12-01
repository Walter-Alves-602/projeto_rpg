"""Porta de saída para hash de senhas."""
from abc import ABC, abstractmethod


class HashSenhaPort(ABC):
    """Gera e confere hashes de senha. O algoritmo (bcrypt, argon2...) é um detalhe do adaptador."""

    @abstractmethod
    def gerar_hash(self, senha: str) -> str:
        """Retorna o hash (com salt) da senha em texto puro."""
        ...

    @abstractmethod
    def verificar(self, senha: str, hash_senha: str) -> bool:
        """True se a senha corresponde ao hash. Nunca lança exceção para hash inválido: retorna False."""
        ...
