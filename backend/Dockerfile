FROM python:3.12-slim

# Traz o uv para instalar direto do pyproject.toml da raiz
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# Instala as dependências Python no ambiente do contêiner
COPY pyproject.toml .
RUN uv pip install --system --no-cache -r pyproject.toml

# Copia o código da API e o banco frota.db já populado
COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
