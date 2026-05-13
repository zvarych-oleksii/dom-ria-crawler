from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from common.messages import Currency, ListingType
from consumer.models import Base, Listing


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_create_listing(session):
    listing = Listing(
        source_url="https://dom.ria.com/uk/realty-1",
        title="2-кім",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        scraped_at=datetime.now(tz=timezone.utc),
        photo_urls=[],
    )
    session.add(listing)
    session.commit()
    assert listing.id is not None


def test_unique_source_url(session):
    common_kwargs = dict(
        title="t",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        scraped_at=datetime.now(tz=timezone.utc),
        photo_urls=[],
    )
    session.add(Listing(source_url="u1", **common_kwargs))
    session.commit()
    session.add(Listing(source_url="u1", **common_kwargs))
    with pytest.raises(Exception):
        session.commit()
