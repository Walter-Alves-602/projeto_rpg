from typing import Optional

import bcrypt

from src.domain.exceptions import DadosInvalidos
from src.domain.models import PapelUsuario, Usuario
from src.domain.ports import UsuarioRepositoryPort


class AutenticacaoService:
    def __init__(self, usuario_repo: UsuarioRepositoryPort):
        self._usuario_repo = usuario_repo

    def registrar_usuario(self, username: str, password: str, papel: PapelUsuario) -> Usuario:
        username = username.strip()
        if not username:
            raise DadosInvalidos("Nome de usuário é obrigatório.")
        if not password:
            raise DadosInvalidos("Senha é obrigatória.")
        if len(password.encode("utf-8")) > 72:
            # Limite do algoritmo bcrypt (versões recentes lançam erro acima disso)
            raise DadosInvalidos("Senha muito longa (máximo de 72 bytes).")
        if self._usuario_repo.buscar_por_username(username):
            raise DadosInvalidos("Nome de usuário já existe.")

        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        novo_usuario = Usuario(username=username, hashed_password=hashed_password, papel=papel)
        self._usuario_repo.salvar(novo_usuario)
        return novo_usuario

    def autenticar_usuario(self, username: str, password: str) -> Optional[Usuario]:
        usuario = self._usuario_repo.buscar_por_username(username.strip())
        if not usuario:
            return None
        try:
            senha_ok = bcrypt.checkpw(password.encode("utf-8"), usuario.hashed_password.encode("utf-8"))
        except ValueError:
            # Hash corrompido/em formato desconhecido
            return None
        return usuario if senha_ok else None
