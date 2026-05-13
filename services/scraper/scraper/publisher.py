import pika

from common.messages import ListingMessage

EXCHANGE = "realestate"
LISTING_RK = "listing.scraped"


def declare(channel: pika.adapters.blocking_connection.BlockingChannel) -> None:
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)


def publish(channel, msg: ListingMessage) -> None:
    body = msg.model_dump_json().encode("utf-8")
    channel.basic_publish(
        exchange=EXCHANGE,
        routing_key=LISTING_RK,
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2, content_type="application/json"
        ),
    )
