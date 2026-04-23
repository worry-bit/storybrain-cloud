FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app/apps/api:/app/packages/orchestration:/app/packages/rag:/app/packages/safety:/app/packages/speech:/app/packages/shared

COPY pyproject.toml README.md ./
COPY apps/api ./apps/api
COPY packages ./packages

RUN pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["uvicorn", "storybrain_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
