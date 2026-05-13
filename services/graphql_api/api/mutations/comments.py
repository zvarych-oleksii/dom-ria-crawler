from graphene import ID, Boolean, Mutation, String
from graphql import GraphQLError

from api.auth import login_required
from api.models import Comment
from api.types.comment import CommentType


class AddComment(Mutation):
    class Arguments:
        listingId = ID(required=True)
        body = String(required=True)

    Output = CommentType

    @login_required
    def mutate(root, info, listingId, body):
        session = info.context["session"]
        comment = Comment(
            user_id=info.context["user_id"],
            listing_id=int(listingId),
            body=body,
        )
        session.add(comment)
        session.flush()
        return comment


class UpdateComment(Mutation):
    class Arguments:
        id = ID(required=True)
        body = String(required=True)

    Output = CommentType

    @login_required
    def mutate(root, info, id, body):
        session = info.context["session"]
        c = session.get(Comment, int(id))
        if c is None or c.user_id != info.context["user_id"]:
            raise GraphQLError("FORBIDDEN")
        c.body = body
        return c


class DeleteComment(Mutation):
    class Arguments:
        id = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, id):
        session = info.context["session"]
        c = session.get(Comment, int(id))
        if c is None or c.user_id != info.context["user_id"]:
            raise GraphQLError("FORBIDDEN")
        session.delete(c)
        return True
