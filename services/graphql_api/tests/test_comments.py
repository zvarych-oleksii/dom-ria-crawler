from datetime import datetime, timezone

from api.auth import hash_password
from api.models import Listing, User
from api.schema import schema
from common.messages import Currency, ListingType


def _ctx_with_user(session, email="u@u.u"):
    user = User(email=email, password_hash=hash_password("secret1"))
    session.add(user)
    session.commit()
    return {"session": session, "user_id": user.id}, user.id


def _make_listing(session):
    listing = Listing(
        source_url="u1",
        title="t",
        currency=Currency.USD,
        city="Київ",
        listing_type=ListingType.SALE,
        photo_urls=[],
        scraped_at=datetime.now(tz=timezone.utc),
    )
    session.add(listing)
    session.commit()
    return listing.id


def test_comment_crud(session):
    listing_id = _make_listing(session)
    ctx, user_id = _ctx_with_user(session)

    add = schema.execute(
        f'mutation {{ addComment(listingId: "{listing_id}", body: "first") {{ id body }} }}',
        context=ctx,
    )
    assert not add.errors
    cid = add.data["addComment"]["id"]

    upd = schema.execute(
        f'mutation {{ updateComment(id: "{cid}", body: "second") {{ body }} }}',
        context=ctx,
    )
    assert upd.data["updateComment"]["body"] == "second"

    delr = schema.execute(
        f'mutation {{ deleteComment(id: "{cid}") }}',
        context=ctx,
    )
    assert delr.data["deleteComment"] is True


def test_comment_requires_auth(session):
    listing_id = _make_listing(session)
    r = schema.execute(
        f'mutation {{ addComment(listingId: "{listing_id}", body: "x") {{ id }} }}',
        context={"session": session, "user_id": None},
    )
    assert r.errors and "UNAUTHENTICATED" in r.errors[0].message
