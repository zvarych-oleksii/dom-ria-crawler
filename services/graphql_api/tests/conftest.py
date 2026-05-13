import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api.models import Base, Category


@pytest.fixture
def engine():
    eng = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(eng)
    with eng.begin() as conn:
        for name in ("FAVORITE", "VIEWED", "NOT_INTERESTED"):
            conn.execute(Category.__table__.insert().values(name=name))
    return eng


@pytest.fixture
def session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)


@pytest.fixture
def session(session_factory):
    s = session_factory()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture(autouse=True)
def jwt_env(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test")
