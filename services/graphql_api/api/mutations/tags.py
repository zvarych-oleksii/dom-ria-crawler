from graphene import ID, Boolean, Mutation, String
from graphql import GraphQLError
from sqlalchemy import select

from api.auth import login_required
from api.models import ListingTag, Tag
from api.types.tag import TagType


class CreateTag(Mutation):
    class Arguments:
        name = String(required=True)

    Output = TagType

    def mutate(root, info, name):
        session = info.context["session"]
        name = name.strip()
        if not name:
            raise GraphQLError("EMPTY_NAME")
        existing = session.execute(
            select(Tag).where(Tag.name == name)
        ).scalar_one_or_none()
        if existing:
            return existing
        tag = Tag(name=name)
        session.add(tag)
        session.flush()
        return tag


class AssignTag(Mutation):
    class Arguments:
        listingId = ID(required=True)
        tagId = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, listingId, tagId):
        session = info.context["session"]
        user_id = info.context["user_id"]
        existing = session.execute(
            select(ListingTag).where(
                ListingTag.user_id == user_id,
                ListingTag.listing_id == int(listingId),
                ListingTag.tag_id == int(tagId),
            )
        ).scalar_one_or_none()
        if existing:
            return True
        session.add(
            ListingTag(
                user_id=user_id, listing_id=int(listingId), tag_id=int(tagId)
            )
        )
        return True


class UnassignTag(Mutation):
    class Arguments:
        listingId = ID(required=True)
        tagId = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, listingId, tagId):
        session = info.context["session"]
        row = session.execute(
            select(ListingTag).where(
                ListingTag.user_id == info.context["user_id"],
                ListingTag.listing_id == int(listingId),
                ListingTag.tag_id == int(tagId),
            )
        ).scalar_one_or_none()
        if row:
            session.delete(row)
        return True
