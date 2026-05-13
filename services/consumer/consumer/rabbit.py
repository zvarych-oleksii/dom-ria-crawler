import json
import logging
import time

import pika
from pika.exceptions import AMQPConnectionError
from sqlalchemy.orm import sessionmaker

from common.messages import ListingMessage
from consumer.upsert import upsert_listing

log = logging.getLogger("consumer")
EXCHANGE = "realestate"
QUEUE = "listings.scraped"
ROUTING_KEY = "listing.scraped"
DEAD_QUEUE = "listings.dead"


def _declare(channel: pika.adapters.blocking_connection.BlockingChannel) -> None:
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
    channel.queue_declare(queue=DEAD_QUEUE, durable=True)
    channel.queue_declare(
        queue=QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": DEAD_QUEUE,
        },
    )
    channel.queue_bind(queue=QUEUE, exchange=EXCHANGE, routing_key=ROUTING_KEY)


def _connect(url: str) -> pika.BlockingConnection:
    last_err: Exception | None = None
    for attempt in range(10):
        try:
            return pika.BlockingConnection(pika.URLParameters(url))
        except AMQPConnectionError as e:
            last_err = e
            log.warning("rabbit not ready (attempt %s): %s", attempt + 1, e)
            time.sleep(3)
    raise RuntimeError(f"cannot connect to rabbit: {last_err}")


def run_consumer(rabbit_url: str, session_factory: sessionmaker) -> None:
    conn = _connect(rabbit_url)
    channel = conn.channel()
    _declare(channel)
    channel.basic_qos(prefetch_count=10)

    def callback(ch, method, properties, body: bytes) -> None:
        try:
            payload = json.loads(body.decode("utf-8"))
            msg = ListingMessage.model_validate(payload)
        except Exception as e:
            log.error("invalid message: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return
        try:
            with session_factory() as session:
                upsert_listing(session, msg)
                session.commit()
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            log.exception("upsert failed: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    channel.basic_consume(queue=QUEUE, on_message_callback=callback)
    log.info("consumer ready, waiting messages")
    channel.start_consuming()
