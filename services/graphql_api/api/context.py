from typing import Any

from common.jwt_utils import decode_token


def build_context(request, session) -> dict[str, Any]:
    ctx: dict[str, Any] = {"session": session, "user_id": None}
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        token = auth.split(" ", 1)[1].strip()
        try:
            ctx["user_id"] = decode_token(token)
        except Exception:
            pass
    return ctx
