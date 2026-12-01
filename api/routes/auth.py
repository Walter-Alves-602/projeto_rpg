"""Rotas de conta: registro, login e usuário atual."""
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import autenticacao_uc, usuario_atual
from api.schemas import ErroOut, LoginIn, RegistroIn, TokenOut, UsuarioOut
from api.security import criar_token_acesso
from src.domain.models import Usuario

router = APIRouter(tags=["auth"])


def _token_para(usuario: Usuario) -> TokenOut:
    return TokenOut(access_token=criar_token_acesso(usuario.id), usuario=UsuarioOut.model_validate(usuario))


@router.post(
    "/auth/register",
    response_model=TokenOut,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": ErroOut}},
)
def registrar(dados: RegistroIn):
    """Cria a conta e já devolve um token de acesso."""
    return _token_para(autenticacao_uc.registrar(dados.username, dados.password, dados.papel))


@router.post("/auth/login", response_model=TokenOut, responses={401: {"model": ErroOut}})
def login(dados: LoginIn):
    """Troca usuário e senha por um token de acesso."""
    usuario = autenticacao_uc.autenticar(dados.username, dados.password)
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário ou senha inválidos.")
    return _token_para(usuario)


@router.get("/usuarios/me", response_model=UsuarioOut, tags=["usuarios"])
def meu_usuario(usuario: Usuario = Depends(usuario_atual)):
    """Dados do usuário dono do token (útil para o app restaurar a sessão)."""
    return usuario
