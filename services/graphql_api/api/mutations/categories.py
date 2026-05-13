from graphene import ID, Boolean, Mutation
from graphql import GraphQLError
from sqlalchemy import select

from api.auth import login_required
from api.models import Category, UserListingCategory
from api.types.enums import CategoryName


class SetCategory(Mutation):
    class Arguments:
        listingId = ID(required=True)
        category = CategoryName(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, listingId, category):
        session = info.context["session"]
        cat_name = getattr(category, "value", category)
        cat = session.execute(
            select(Category).where(Category.name == cat_name)
        ).scalar_one_or_none()
        if cat is None:
            raise GraphQLError("UNKNOWN_CATEGORY")
        uid = info.context["user_id"]
        lid = int(listingId)
        existing = session.execute(
            select(UserListingCategory).where(
                UserListingCategory.user_id == uid,
                UserListingCategory.listing_id == lid,
            )
        ).scalar_one_or_none()
        if existing:
            existing.category_id = cat.id
        else:
            session.add(
                UserListingCategory(
                    user_id=uid, listing_id=lid, category_id=cat.id
                )
            )
        return True


class ClearCategory(Mutation):
    class Arguments:
        listingId = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, listingId):
        session = info.context["session"]
        row = session.execute(
            select(UserListingCategory).where(
                UserListingCategory.user_id == info.context["user_id"],
                UserListingCategory.listing_id == int(listingId),
            )
        ).scalar_one_or_none()
        if row:
            session.delete(row)
        return True
