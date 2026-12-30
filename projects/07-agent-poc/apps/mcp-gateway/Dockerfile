FROM python:3.12-slim AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/apps/mcp-gateway

COPY pyproject.toml ./
COPY apps/mcp-gateway/pyproject.toml ./apps/mcp-gateway/
COPY apps/mcp-gateway/src ./apps/mcp-gateway/src

RUN pip install --no-cache-dir fastapi uvicorn httpx pydantic

EXPOSE 8080
CMD ["uvicorn", "src.server:app", "--host", "0.0.0.0", "--port", "8080"]

