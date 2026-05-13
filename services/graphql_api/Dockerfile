FROM python:3.10-slim

WORKDIR /app

COPY services/common /common
COPY services/consumer /consumer
COPY services/graphql_api /app

RUN pip install --no-cache-dir -e /common && \
    pip install --no-cache-dir -e /consumer && \
    pip install --no-cache-dir -e .

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

CMD ["python", "-m", "api"]
