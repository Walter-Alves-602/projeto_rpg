"""Adaptador de saída: implementação da HashSenhaPort com bcrypt."""
import bcrypt

from src.domain.ports import HashSenhaPort


class BcryptHashSenha(HashSenhaPort):
    """Adaptador de saída: hash de senha com bcrypt."""

    def gerar_hash(self, senha: str) -> str:
        return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verificar(self, senha: str, hash_senha: str) -> bool:
        try:
            return bcrypt.checkpw(senha.encode("utf-8"), hash_senha.encode("utf-8"))
        except ValueError:
            # Hash corrompido ou senha acima do limite do algoritmo
            return False
