"""Ponto de entrada: sobe o servidor da API com uvicorn (configurável por HOST, PORT e RELOAD)."""
import os

import uvicorn
from dotenv import load_dotenv

# Em desenvolvimento, lê variáveis do arquivo .env (ex.: DATABASE_URL, SECRET_KEY).
# Em produção, a plataforma de hospedagem define as variáveis; o .env nem existe lá.
# Variáveis já definidas no ambiente têm prioridade sobre o arquivo.
load_dotenv()

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
        reload=os.environ.get("RELOAD", "false").lower() == "true",
    )
