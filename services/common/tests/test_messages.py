from datetime import datetime, timezone

from common.messages import Currency, ListingMessage, ListingType


def test_listing_message_minimal_valid():
    m = ListingMessage(
        source_url="https://dom.ria.com/uk/realty-x",
        title="2-кім",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        scraped_at=datetime.now(tz=timezone.utc),
    )
    assert m.source_url.endswith("realty-x")
    assert m.photo_urls == []
