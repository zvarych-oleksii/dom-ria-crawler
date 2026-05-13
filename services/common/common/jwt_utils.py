import os
from datetime import datetime, timedelta, timezone

import jwt


def _secret() -> str:
    return os.environ["JWT_SECRET"]


def encode_token(user_id: int, ttl_hours: int = 24) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(tz=timezone.utc) + timedelta(hours=ttl_hours),
    }
    return jwt.encode(payload, _secret(), algorithm="HS256")


def decode_token(token: str) -> int:
    data = jwt.decode(token, _secret(), algorithms=["HS256"])
    return int(data["sub"])
