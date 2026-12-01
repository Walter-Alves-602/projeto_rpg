"""Caso de uso de contas: registro, login e consulta de usuário."""
from typing import Optional

from src.domain.exceptions import DadosInvalidos
from src.domain.models import PapelUsuario, Usuario
from src.domain.ports import HashSenhaPort, UsuarioRepositoryPort

TAMANHO_MAX_SENHA_BYTES = 72  # limite do bcrypt; mantido aqui como regra de negócio


class AutenticacaoUseCase:
    """
    Não sabe nada de tokens ou HTTP: só valida credenciais. Quem emite o token JWT
    é o adaptador de entrada (api/security.py), depois que `autenticar` devolve o usuário.
    """

    def __init__(self, usuario_repository: UsuarioRepositoryPort, hash_senha: HashSenhaPort):
        self._usuarios = usuario_repository
        self._hash = hash_senha

    def registrar(self, username: str, senha: str, papel: PapelUsuario) -> Usuario:
        """Cria a conta guardando apenas o hash da senha. Username é único."""
        username = username.strip()
        if not username:
            raise DadosInvalidos("Nome de usuário é obrigatório.")
        if not senha:
            raise DadosInvalidos("Senha é obrigatória.")
        if len(senha.encode("utf-8")) > TAMANHO_MAX_SENHA_BYTES:
            raise DadosInvalidos(f"Senha muito longa (máximo de {TAMANHO_MAX_SENHA_BYTES} bytes).")
        if self._usuarios.buscar_por_username(username):
            raise DadosInvalidos("Nome de usuário já existe.")

        usuario = Usuario(username=username, hashed_password=self._hash.gerar_hash(senha), papel=papel)
        self._usuarios.salvar(usuario)
        return usuario

    def autenticar(self, username: str, senha: str) -> Optional[Usuario]:
        """Retorna o usuário se as credenciais estiverem corretas; senão None."""
        usuario = self._usuarios.buscar_por_username(username.strip())
        if usuario and self._hash.verificar(senha, usuario.hashed_password):
            return usuario
        return None

    def buscar_usuario(self, usuario_id: str) -> Optional[Usuario]:
        """Usado para carregar o usuário a partir do id contido no token."""
        return self._usuarios.buscar_por_id(usuario_id)
