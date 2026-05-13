import graphene
from graphene import ID, Int, List, NonNull, ObjectType
from sqlalchemy import func, select

from api.models import (
    Category,
    Comment,
    Listing,
    ListingTag,
    Tag,
    UserListingCategory,
)
from api.types.comment import CommentType
from api.types.enums import CategoryName, ListingOrderBy
from api.types.listing import ListingConnection, ListingFilter, ListingType_
from api.types.saved_search import SavedSearchType
from api.types.tag import TagType
from api.types.user import UserType


def _apply_filters(stmt, f, *, user_id: int | None):
    if not f:
        return stmt
    if f.city:
        stmt = stmt.where(Listing.city == f.city)
    if f.district:
        stmt = stmt.where(Listing.district == f.district)
    if f.minPrice is not None:
        stmt = stmt.where(
            (Listing.price_usd >= f.minPrice) | (Listing.price_uah >= f.minPrice)
        )
    if f.maxPrice is not None:
        stmt = stmt.where(
            (Listing.price_usd <= f.maxPrice) | (Listing.price_uah <= f.maxPrice)
        )
    if f.currency:
        stmt = stmt.where(Listing.currency == f.currency)
    if f.rooms:
        stmt = stmt.where(Listing.rooms.in_(f.rooms))
    if f.listingType:
        stmt = stmt.where(Listing.listing_type == f.listingType)
    if f.minArea is not None:
        stmt = stmt.where(Listing.area_total >= f.minArea)
    if f.maxArea is not None:
        stmt = stmt.where(Listing.area_total <= f.maxArea)
    if f.hasTagIds and user_id is not None:
        sub = select(ListingTag.listing_id).where(
            ListingTag.user_id == user_id,
            ListingTag.tag_id.in_(f.hasTagIds),
        )
        stmt = stmt.where(Listing.id.in_(sub))
    if f.categoryName and user_id is not None:
        sub = (
            select(UserListingCategory.listing_id)
            .join(Category, Category.id == UserListingCategory.category_id)
            .where(
                UserListingCategory.user_id == user_id,
                Category.name == f.categoryName,
            )
        )
        stmt = stmt.where(Listing.id.in_(sub))
    return stmt


def _order(stmt, order):
    if order == ListingOrderBy.PRICE_ASC:
        return stmt.order_by(Listing.price_usd.asc().nullslast(), Listing.id)
    if order == ListingOrderBy.PRICE_DESC:
        return stmt.order_by(Listing.price_usd.desc().nullslast(), Listing.id)
    if order == ListingOrderBy.AREA_DESC:
        return stmt.order_by(Listing.area_total.desc().nullslast(), Listing.id)
    return stmt.order_by(Listing.scraped_at.desc(), Listing.id)


class CategoryType(ObjectType):
    class Meta:
        name = "Category"

    id = ID(required=True)
    name = CategoryName(required=True)


class Query(ObjectType):
    listings = graphene.Field(
        NonNull(ListingConnection),
        first=Int(default_value=20),
        offset=Int(default_value=0),
        filter=ListingFilter(),
        orderBy=ListingOrderBy(default_value=ListingOrderBy.SCRAPED_AT_DESC),
    )
    listing = graphene.Field(ListingType_, id=ID(required=True))
    me = graphene.Field(UserType)
    myComments = graphene.Field(
        NonNull(List(NonNull(CommentType))), listingId=ID()
    )
    mySavedSearches = graphene.Field(NonNull(List(NonNull(SavedSearchType))))
    myCategorized = graphene.Field(
        NonNull(List(NonNull(ListingType_))),
        category=CategoryName(required=True),
    )
    tags = graphene.Field(NonNull(List(NonNull(TagType))))
    categories = graphene.Field(NonNull(List(NonNull(CategoryType))))

    def resolve_listings(self, info, first, offset, orderBy, filter=None):
        session = info.context["session"]
        user_id = info.context.get("user_id")
        base = select(Listing)
        base = _apply_filters(base, filter, user_id=user_id)
        total = session.execute(
            select(func.count()).select_from(base.subquery())
        ).scalar_one()
        rows = (
            session.execute(_order(base, orderBy).limit(first + 1).offset(offset))
            .scalars()
            .all()
        )
        has_next = len(rows) > first
        nodes = rows[:first]
        return ListingConnection(
            nodes=nodes, totalCount=total, hasNextPage=has_next
        )

    def resolve_listing(self, info, id):
        session = info.context["session"]
        return session.get(Listing, int(id))

    def resolve_me(self, info):
        uid = info.context.get("user_id")
        if uid is None:
            return None
        from api.models import User

        return info.context["session"].get(User, uid)

    def resolve_myComments(self, info, listingId=None):
        uid = info.context.get("user_id")
        if uid is None:
            return []
        session = info.context["session"]
        stmt = (
            select(Comment)
            .where(Comment.user_id == uid)
            .order_by(Comment.created_at.desc())
        )
        if listingId is not None:
            stmt = stmt.where(Comment.listing_id == int(listingId))
        return session.execute(stmt).scalars().all()

    def resolve_mySavedSearches(self, info):
        uid = info.context.get("user_id")
        if uid is None:
            return []
        from api.models import SavedSearch

        return (
            info.context["session"]
            .execute(
                select(SavedSearch)
                .where(SavedSearch.user_id == uid)
                .order_by(SavedSearch.created_at.desc())
            )
            .scalars()
            .all()
        )

    def resolve_myCategorized(self, info, category):
        uid = info.context.get("user_id")
        if uid is None:
            return []
        session = info.context["session"]
        return (
            session.execute(
                select(Listing)
                .join(
                    UserListingCategory,
                    UserListingCategory.listing_id == Listing.id,
                )
                .join(
                    Category, Category.id == UserListingCategory.category_id
                )
                .where(
                    UserListingCategory.user_id == uid,
                    Category.name == category,
                )
            )
            .scalars()
            .all()
        )

    def resolve_tags(self, info):
        return (
            info.context["session"]
            .execute(select(Tag).order_by(Tag.name))
            .scalars()
            .all()
        )

    def resolve_categories(self, info):
        return (
            info.context["session"]
            .execute(select(Category).order_by(Category.name))
            .scalars()
            .all()
        )
