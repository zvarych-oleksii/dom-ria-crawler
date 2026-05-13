import json
import logging

from common.messages import ScrapeRequest

REQUEST_QUEUE = "scrape.requests"
REQUEST_RK = "scrape.requested"
EXCHANGE = "realestate"

log = logging.getLogger("scraper.requests")


def declare(channel) -> None:
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
    channel.queue_declare(queue=REQUEST_QUEUE, durable=True)
    channel.queue_bind(queue=REQUEST_QUEUE, exchange=EXCHANGE, routing_key=REQUEST_RK)


def consume(channel, on_request) -> None:
    def callback(ch, method, properties, body: bytes):
        try:
            req = ScrapeRequest.model_validate(json.loads(body))
        except Exception as e:
            log.error("invalid request: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return
        try:
            on_request(req)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            log.exception("scrape failed: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    channel.basic_consume(queue=REQUEST_QUEUE, on_message_callback=callback)
    log.info("scraper waiting for requests")
    channel.start_consuming()
