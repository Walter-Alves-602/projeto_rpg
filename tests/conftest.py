"""
Configuração comum a todos os testes.

Lê do arquivo `.env` APENAS a variável TEST_DATABASE_URL (banco descartável de testes).
De propósito, não carrega o .env inteiro: se ele tiver uma DATABASE_URL de produção,
os testes nunca devem usá-la.
"""
import os
from pathlib import Path

from dotenv import dotenv_values

_ENV = Path(__file__).resolve().parents[1] / ".env"
if _ENV.exists() and "TEST_DATABASE_URL" not in os.environ:
    url = dotenv_values(_ENV).get("TEST_DATABASE_URL")
    if url:
        os.environ["TEST_DATABASE_URL"] = url

# Garantia extra: nenhum teste roda contra a DATABASE_URL de produção por acidente
os.environ.pop("DATABASE_URL", None)
