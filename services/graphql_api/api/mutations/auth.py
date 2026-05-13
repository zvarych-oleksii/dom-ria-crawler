import graphene
from graphene import Mutation, NonNull, String
from graphql import GraphQLError
from sqlalchemy import select

from api.auth import hash_password, verify_password
from api.models import User
from api.types.user import UserType
from common.jwt_utils import encode_token


class AuthPayload(graphene.ObjectType):
    token = String(required=True)
    user = NonNull(UserType)


class Register(Mutation):
    class Arguments:
        email = String(required=True)
        password = String(required=True)

    Output = AuthPayload

    def mutate(root, info, email, password):
        session = info.context["session"]
        email = email.strip().lower()
        if len(password) < 6:
            raise GraphQLError("PASSWORD_TOO_SHORT")
        existing = session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()
        if existing is not None:
            raise GraphQLError("EMAIL_EXISTS")
        user = User(email=email, password_hash=hash_password(password))
        session.add(user)
        session.flush()
        return AuthPayload(token=encode_token(user.id), user=user)


class Login(Mutation):
    class Arguments:
        email = String(required=True)
        password = String(required=True)

    Output = AuthPayload

    def mutate(root, info, email, password):
        session = info.context["session"]
        email = email.strip().lower()
        user = session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()
        if user is None or not verify_password(password, user.password_hash):
            raise GraphQLError("INVALID_CREDENTIALS")
        return AuthPayload(token=encode_token(user.id), user=user)
