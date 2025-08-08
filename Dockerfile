FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml poetry.lock ./


RUN pip install --no-cache-dir poetry \
    && poetry config virtualenvs.create false \
    && poetry install --no-root \
    && pip uninstall -y poetry

COPY src/ src/
COPY alembic.ini ./

RUN mkdir -p /app/data

RUN useradd -m -u 1000 app \
    && chown -R app:app /app

USER app

ENV PYTHONPATH=/app \
    PYTHONUNBUFFERED=1

CMD uvicorn src.web.main:app --host ${APP_HOST:-0.0.0.0} --port ${APP_PORT:-8000}