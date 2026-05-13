import graphene
from graphene import ID, Boolean, Int, Mutation
from graphql import GraphQLError
from sqlalchemy import select

from api.auth import login_required
from api.models import Rating


class RatingType(graphene.ObjectType):
    class Meta:
        name = "Rating"

    listingId = ID(required=True)
    score = Int(required=True)

    def resolve_listingId(self, info):
        return self.listing_id


class SetRating(Mutation):
    class Arguments:
        listingId = ID(required=True)
        score = Int(required=True)

    Output = RatingType

    @login_required
    def mutate(root, info, listingId, score):
        if not 1 <= score <= 5:
            raise GraphQLError("BAD_SCORE")
        session = info.context["session"]
        uid = info.context["user_id"]
        lid = int(listingId)
        existing = session.execute(
            select(Rating).where(Rating.user_id == uid, Rating.listing_id == lid)
        ).scalar_one_or_none()
        if existing:
            existing.score = score
            return existing
        r = Rating(user_id=uid, listing_id=lid, score=score)
        session.add(r)
        session.flush()
        return r


class ClearRating(Mutation):
    class Arguments:
        listingId = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, listingId):
        session = info.context["session"]
        row = session.execute(
            select(Rating).where(
                Rating.user_id == info.context["user_id"],
                Rating.listing_id == int(listingId),
            )
        ).scalar_one_or_none()
        if row:
            session.delete(row)
        return True
