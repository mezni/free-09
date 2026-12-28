FROM python:3.12-slim
WORKDIR /app
COPY apps/control-plane/src ./apps/control-plane/src
RUN pip install --no-cache-dir fastapi uvicorn pydantic pyyaml httpx
ENV PYTHONPATH=/app/apps/control-plane/src
CMD ["uvicorn", "agent_platform.main:app", "--host", "0.0.0.0", "--port", "8000"]
