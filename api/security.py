"""Emissão e validação dos tokens JWT de acesso (detalhe do adaptador HTTP, fora do núcleo)."""
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt

from api.config import ACCESS_TOKEN_EXPIRE_MINUTES, JWT_ALGORITHM, SECRET_KEY


def criar_token_acesso(usuario_id: str) -> str:
    """Token assinado com SECRET_KEY. `sub` = id do usuário; `exp` = expiração (claims padrão do JWT)."""
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": usuario_id,
        "iat": agora,
        "exp": agora + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def obter_usuario_id_do_token(token: str) -> Optional[str]:
    """Retorna o id do usuário se o token for válido e não estiver expirado; senão None."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM], options={"require": ["sub", "exp"]})
    except jwt.PyJWTError:
        return None
    return payload.get("sub")
