from datetime import datetime, timezone

from api.auth import hash_password
from api.models import Listing, User
from api.schema import schema
from common.messages import Currency, ListingType


def _setup(session):
    user = User(email="t@t.t", password_hash=hash_password("secret1"))
    listing = Listing(
        source_url="u1",
        title="t",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        photo_urls=[],
        scraped_at=datetime.now(tz=timezone.utc),
    )
    session.add_all([user, listing])
    session.commit()
    return {"session": session, "user_id": user.id}, user.id, listing.id


def test_tag_assign_unassign(session):
    ctx, _, lid = _setup(session)
    t = schema.execute(
        'mutation { createTag(name: "metro") { id } }', context=ctx
    )
    tid = t.data["createTag"]["id"]
    r = schema.execute(
        f'mutation {{ assignTag(listingId: "{lid}", tagId: "{tid}") }}',
        context=ctx,
    )
    assert r.data["assignTag"] is True
    r2 = schema.execute(
        f'mutation {{ unassignTag(listingId: "{lid}", tagId: "{tid}") }}',
        context=ctx,
    )
    assert r2.data["unassignTag"] is True


def test_rating_upsert(session):
    ctx, _, lid = _setup(session)
    r1 = schema.execute(
        f'mutation {{ setRating(listingId: "{lid}", score: 4) {{ score }} }}',
        context=ctx,
    )
    assert r1.data["setRating"]["score"] == 4
    r2 = schema.execute(
        f'mutation {{ setRating(listingId: "{lid}", score: 5) {{ score }} }}',
        context=ctx,
    )
    assert r2.data["setRating"]["score"] == 5


def test_category_set_clear(session):
    ctx, _, lid = _setup(session)
    r1 = schema.execute(
        f'mutation {{ setCategory(listingId: "{lid}", category: FAVORITE) }}',
        context=ctx,
    )
    assert r1.data["setCategory"] is True
    r2 = schema.execute(
        f'mutation {{ clearCategory(listingId: "{lid}") }}', context=ctx
    )
    assert r2.data["clearCategory"] is True
