FROM python:3.10-slim

WORKDIR /app

COPY services/common /common
COPY services/consumer /app

RUN pip install --no-cache-dir -e /common && \
    pip install --no-cache-dir -e .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "consumer"]
