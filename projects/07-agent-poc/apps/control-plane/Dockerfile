FROM python:3.12-slim AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/apps/control-plane/src

COPY pyproject.toml ./
COPY apps/control-plane/pyproject.toml ./apps/control-plane/
COPY apps/control-plane/src ./apps/control-plane/src

RUN pip install --no-cache-dir fastapi uvicorn pydantic

EXPOSE 8000
CMD ["uvicorn", "agent_platform.main:app", "--host", "0.0.0.0", "--port", "8000"]

