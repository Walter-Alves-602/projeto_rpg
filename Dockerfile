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

# Não roda como root dentro do container
RUN useradd --create-home appuser
USER appuser

# As plataformas informam a porta pela variável PORT
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
