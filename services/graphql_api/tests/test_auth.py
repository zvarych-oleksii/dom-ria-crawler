from api.schema import schema


def _run(mutation, ctx):
    return schema.execute(mutation, context=ctx)


def test_register_then_login(session):
    ctx = {"session": session, "user_id": None}
    r = _run(
        'mutation { register(email: "a@b.c", password: "secret1") { token user { email } } }',
        ctx,
    )
    assert not r.errors
    assert r.data["register"]["user"]["email"] == "a@b.c"
    token = r.data["register"]["token"]
    assert token

    l = _run(
        'mutation { login(email: "a@b.c", password: "secret1") { token user { id } } }',
        ctx,
    )
    assert not l.errors
    assert l.data["login"]["token"]


def test_login_wrong_password(session):
    ctx = {"session": session, "user_id": None}
    _run(
        'mutation { register(email: "x@y.z", password: "secret1") { token } }',
        ctx,
    )
    r = _run(
        'mutation { login(email: "x@y.z", password: "bad") { token } }', ctx
    )
    assert r.errors and "INVALID_CREDENTIALS" in r.errors[0].message


def test_register_duplicate(session):
    ctx = {"session": session, "user_id": None}
    _run(
        'mutation { register(email: "d@d.d", password: "secret1") { token } }',
        ctx,
    )
    r = _run(
        'mutation { register(email: "d@d.d", password: "secret1") { token } }',
        ctx,
    )
    assert r.errors and "EMAIL_EXISTS" in r.errors[0].message
