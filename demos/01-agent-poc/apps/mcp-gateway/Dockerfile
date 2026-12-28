FROM python:3.12-slim
WORKDIR /app
COPY apps/mcp-gateway/src ./apps/mcp-gateway/src
RUN pip install --no-cache-dir fastapi uvicorn httpx
ENV PYTHONPATH=/app/apps/mcp-gateway/src
CMD ["uvicorn", "mcp_gateway.server:app", "--host", "0.0.0.0", "--port", "8080"]
