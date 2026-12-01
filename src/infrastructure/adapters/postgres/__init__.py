"""Adaptadores de saída para PostgreSQL (usados em produção quando DATABASE_URL está definida)."""
from .mesa_repository import PostgresMesaRepository
from .personagem_repository import PostgresPersonagemRepository
from .usuario_repository import PostgresUsuarioRepository

__all__ = ["PostgresMesaRepository", "PostgresPersonagemRepository", "PostgresUsuarioRepository"]
