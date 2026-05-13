from api.auth import hash_password
from api.models import User
from api.schema import schema


def _ctx(session):
    user = User(email="s@s.s", password_hash=hash_password("secret1"))
    session.add(user)
    session.commit()
    return {"session": session, "user_id": user.id}


def test_saved_search_crud(session):
    ctx = _ctx(session)
    create = schema.execute(
        'mutation { createSavedSearch(name: "Київ 2k", filters: {city: "Київ", rooms: [2]}) { id name } }',
        context=ctx,
    )
    assert not create.errors
    sid = create.data["createSavedSearch"]["id"]

    upd = schema.execute(
        f'mutation {{ updateSavedSearch(id: "{sid}", name: "renamed") {{ name }} }}',
        context=ctx,
    )
    assert upd.data["updateSavedSearch"]["name"] == "renamed"

    delr = schema.execute(
        f'mutation {{ deleteSavedSearch(id: "{sid}") }}', context=ctx
    )
    assert delr.data["deleteSavedSearch"] is True


def test_run_saved_search_publishes(session, monkeypatch):
    ctx = _ctx(session)
    create = schema.execute(
        'mutation { createSavedSearch(name: "x", filters: {city: "Київ"}) { id } }',
        context=ctx,
    )
    sid = create.data["createSavedSearch"]["id"]
    called = {}
    monkeypatch.setattr(
        "api.mutations.saved_searches.publish_scrape_request",
        lambda req: called.update({"req": req}),
    )
    r = schema.execute(
        f'mutation {{ runSavedSearch(id: "{sid}") }}', context=ctx
    )
    assert r.data["runSavedSearch"] is True
    assert called["req"].filters.city == "Київ"
