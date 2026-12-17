FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && addgroup --system aiworker \
    && adduser --system --ingroup aiworker aiworker

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY ai_engine /app/ai_engine
RUN chown -R aiworker:aiworker /app

USER aiworker

CMD ["python", "-c", "import ai_engine; print('AI Engine ready:', ai_engine.__version__)"]
