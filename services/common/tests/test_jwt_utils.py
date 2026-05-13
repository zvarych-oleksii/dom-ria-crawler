import jwt
import pytest

from common.jwt_utils import decode_token, encode_token


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")


def test_encode_then_decode_returns_user_id():
    token = encode_token(42)
    assert decode_token(token) == 42


def test_decode_expired_token_raises():
    token = encode_token(1, ttl_hours=-1)
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_token(token)
