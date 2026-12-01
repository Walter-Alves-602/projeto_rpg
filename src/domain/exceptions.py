"""Exceções de domínio: expressam violações de regra sem depender de HTTP ou de outra interface."""


class ErroDeDominio(Exception):
    """Base de todas as exceções de domínio."""


class RecursoNaoEncontrado(ErroDeDominio):
    """Mesa, personagem, usuário ou habilidade inexistente."""


class DadosInvalidos(ErroDeDominio):
    """Dados que violam uma regra de negócio (nível fora do limite, nome vazio, duplicidade...)."""


class AcessoNegado(ErroDeDominio):
    """O usuário não tem permissão para a operação (ex.: não é mestre da mesa ou dono do personagem)."""
