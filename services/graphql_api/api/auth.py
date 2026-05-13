from functools import wraps

from graphql import GraphQLError
from passlib.hash import bcrypt


def hash_password(plain: str) -> str:
    return bcrypt.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.verify(plain, hashed)
    except Exception:
        return False


def login_required(fn):
    @wraps(fn)
    def wrapper(root, info, *args, **kwargs):
        if info.context.get("user_id") is None:
            raise GraphQLError("UNAUTHENTICATED")
        return fn(root, info, *args, **kwargs)

    return wrapper
