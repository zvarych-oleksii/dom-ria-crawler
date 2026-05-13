FROM python:3.10-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
      chromium chromium-driver \
      ca-certificates fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

ENV CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY services/common /common
COPY services/scraper /app

RUN pip install --no-cache-dir -e /common && \
    pip install --no-cache-dir -e .

CMD ["python", "-m", "scraper"]
