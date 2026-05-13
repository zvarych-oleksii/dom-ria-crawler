from sqlalchemy import select
from sqlalchemy.orm import Session

from common.messages import ListingMessage
from consumer.models import Listing

_UPDATABLE_FIELDS = (
    "title",
    "price_usd",
    "price_uah",
    "currency",
    "rooms",
    "area_total",
    "area_living",
    "area_kitchen",
    "floor",
    "floors_total",
    "city",
    "district",
    "address",
    "description",
    "photo_urls",
    "listing_type",
    "posted_at",
    "scraped_at",
)


def upsert_listing(session: Session, msg: ListingMessage) -> Listing:
    existing = session.execute(
        select(Listing).where(Listing.source_url == msg.source_url)
    ).scalar_one_or_none()
    if existing is None:
        listing = Listing(
            source_url=msg.source_url,
            **{f: getattr(msg, f) for f in _UPDATABLE_FIELDS},
        )
        session.add(listing)
        return listing
    for f in _UPDATABLE_FIELDS:
        setattr(existing, f, getattr(msg, f))
    return existing
