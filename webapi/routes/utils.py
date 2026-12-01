from html import escape

from fastapi.responses import HTMLResponse


def pagina_erro(mensagem: str, status_code: int = 400) -> HTMLResponse:
    """Página de erro simples, com a mensagem escapada para evitar injeção de HTML."""
    return HTMLResponse(
        f'<h2>{escape(mensagem)}</h2><p><a href="/user_page">Voltar</a></p>',
        status_code=status_code,
    )
