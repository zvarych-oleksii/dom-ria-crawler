import os

import pika

from common.messages import ScrapeRequest

EXCHANGE = "realestate"
REQUEST_RK = "scrape.requested"


def publish_scrape_request(req: ScrapeRequest) -> None:
    url = os.environ["RABBITMQ_URL"]
    conn = pika.BlockingConnection(pika.URLParameters(url))
    try:
        ch = conn.channel()
        ch.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
        ch.basic_publish(
            exchange=EXCHANGE,
            routing_key=REQUEST_RK,
            body=req.model_dump_json().encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2, content_type="application/json"
            ),
        )
    finally:
        conn.close()
