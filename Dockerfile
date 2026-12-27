FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

COPY pyproject.toml .
COPY websec_lab ./websec_lab

RUN python -m pip install --no-cache-dir . \
    && groupadd --gid 10001 websec \
    && useradd --uid 10001 --gid 10001 --no-create-home websec \
    && mkdir -p /app/reports /data \
    && chown 10001:10001 /data

WORKDIR /app

COPY reports/baseline-assessment.json /app/reports/
COPY reports/retest-assessment.json /app/reports/

WORKDIR /data

USER 10001:10001

EXPOSE 8000 8001

CMD ["python", "-m", "uvicorn", "websec_lab.lab.main:app", "--host", "0.0.0.0", "--port", "8000"]