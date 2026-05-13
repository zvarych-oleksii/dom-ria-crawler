import logging
import os
import sys

import pika

from common.messages import ListingType, ScrapeFilters, ScrapeRequest
from scraper.dom_ria import scrape_results
from scraper.driver import make_driver
from scraper.publisher import declare as decl_pub
from scraper.publisher import publish
from scraper.request_consumer import consume
from scraper.request_consumer import declare as decl_req

SEED_REQUESTS = [
    ScrapeRequest(filters=ScrapeFilters(city="Київ", listing_type=ListingType.SALE)),
    ScrapeRequest(
        filters=ScrapeFilters(city="Львів", listing_type=ListingType.RENT_LONG)
    ),
    ScrapeRequest(filters=ScrapeFilters(city="Одеса", listing_type=ListingType.SALE)),
]


def run_scrape(channel, req: ScrapeRequest) -> int:
    count = 0
    driver = make_driver(headless=True)
    try:
        for msg in scrape_results(driver, req.filters, max_pages=2):
            publish(channel, msg)
            count += 1
    finally:
        driver.quit()
    logging.info(
        "scrape done: %s listings (saved_search=%s)",
        count,
        req.saved_search_id,
    )
    return count


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    conn = pika.BlockingConnection(pika.URLParameters(os.environ["RABBITMQ_URL"]))
    channel = conn.channel()
    decl_pub(channel)
    decl_req(channel)

    if os.environ.get("SCRAPER_SEED", "true").lower() == "true":
        for req in SEED_REQUESTS:
            try:
                run_scrape(channel, req)
            except Exception as e:
                logging.exception("seed scrape failed: %s", e)

    consume(channel, lambda req: run_scrape(channel, req))
    return 0


if __name__ == "__main__":
    sys.exit(main())
