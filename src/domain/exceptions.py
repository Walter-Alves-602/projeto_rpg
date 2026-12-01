class RecursoNaoEncontrado(LookupError):
    """Mesa, personagem ou usuário inexistente."""


class DadosInvalidos(ValueError):
    """Dados que violam uma regra de negócio (nível fora do limite, nome vazio, duplicidade...)."""
