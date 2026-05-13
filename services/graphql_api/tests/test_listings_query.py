from datetime import datetime, timezone

from api.models import Listing
from api.schema import schema
from common.messages import Currency, ListingType


def _make_listing(session, **overrides):
    base = dict(
        source_url=f"u-{overrides.get('source_url', '1')}",
        title="t",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        photo_urls=[],
        scraped_at=datetime.now(tz=timezone.utc),
    )
    base.update(overrides)
    listing = Listing(**base)
    session.add(listing)
    session.commit()
    return listing


def test_listings_query_returns_pagination(session, session_factory):
    for i in range(3):
        _make_listing(session, source_url=str(i), price_usd=100 * i)
    result = schema.execute(
        """
        query {
          listings(first: 2, offset: 0) {
            nodes { id priceUsd }
            totalCount
            hasNextPage
          }
        }
        """,
        context={"session": session, "user_id": None},
    )
    assert not result.errors
    data = result.data["listings"]
    assert data["totalCount"] == 3
    assert data["hasNextPage"] is True
    assert len(data["nodes"]) == 2


def test_listings_query_filter_by_city(session):
    _make_listing(session, source_url="kv1", city="Київ")
    _make_listing(session, source_url="lv1", city="Львів")
    result = schema.execute(
        """
        query { listings(filter: {city: "Львів"}) { nodes { id } totalCount } }
        """,
        context={"session": session, "user_id": None},
    )
    assert not result.errors
    assert result.data["listings"]["totalCount"] == 1
