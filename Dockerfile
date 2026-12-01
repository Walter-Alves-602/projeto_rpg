# Imagem de produção da API. Funciona em Render, Railway, Fly.io, Cloud Run ou qualquer VPS com Docker.
FROM python:3.14-slim

# Saída do Python sem buffer (logs aparecem na hora) e sem gerar arquivos .pyc
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependências primeiro: esta camada fica em cache enquanto requirements.txt não mudar
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY api ./api
COPY src ./src

# Não roda como root dentro do container. /app/data é a única pasta gravável:
# usada pelo SQLite quando não há DATABASE_URL (útil para testar a imagem sem banco externo;
# em produção use PostgreSQL, pois o disco do container é apagado a cada deploy).
RUN useradd --create-home appuser && mkdir -p /app/data && chown appuser /app/data
USER appuser
ENV RPG_DB_PATH=/app/data/rpg.db

# As plataformas informam a porta pela variável PORT
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
