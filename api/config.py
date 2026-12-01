"""Configurações da API lidas de variáveis de ambiente (ver tabela no README)."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    SECRET_KEY = secrets.token_urlsafe(32)
    logger.warning("SECRET_KEY não definida: usando uma chave temporária (os tokens serão invalidados ao reiniciar).")

JWT_ALGORITHM = "HS256"
# Padrão de 7 dias: o app fica logado durante a semana entre sessões de jogo
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24 * 7)))

# Origens liberadas para CORS (só necessário para clientes web, ex.: Flutter Web). Separadas por vírgula.
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
