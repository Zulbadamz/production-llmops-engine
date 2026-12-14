FROM python:3.11-slim AS build
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml .
RUN uv sync --no-install-project
FROM python:3.11-slim
RUN useradd -m appuser
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY src src
ENV PATH=/app/.venv/bin:$PATH
USER appuser
CMD ["uvicorn","src.main:app","--host","0.0.0.0","--port","8000"]
