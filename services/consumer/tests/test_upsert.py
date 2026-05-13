from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from common.messages import Currency, ListingMessage, ListingType
from consumer.models import Base, Listing
from consumer.upsert import upsert_listing


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def _msg(url: str, price: int = 50000) -> ListingMessage:
    return ListingMessage(
        source_url=url,
        title="2-кім",
        price_usd=price,
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        scraped_at=datetime.now(tz=timezone.utc),
    )


def test_upsert_inserts_when_new(session):
    upsert_listing(session, _msg("u1"))
    session.commit()
    row = session.execute(
        select(Listing).where(Listing.source_url == "u1")
    ).scalar_one()
    assert row.price_usd == 50000


def test_upsert_updates_when_existing(session):
    upsert_listing(session, _msg("u1", price=50000))
    session.commit()
    upsert_listing(session, _msg("u1", price=60000))
    session.commit()
    rows = (
        session.execute(select(Listing).where(Listing.source_url == "u1"))
        .scalars()
        .all()
    )
    assert len(rows) == 1
    assert rows[0].price_usd == 60000
