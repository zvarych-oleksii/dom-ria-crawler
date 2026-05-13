import graphene
from graphene import (
    ID,
    Boolean,
    DateTime,
    Float,
    Int,
    List,
    NonNull,
    ObjectType,
    String,
)
from sqlalchemy import select

from api.models import Category as DBCat
from api.models import Comment as DBComment
from api.models import Listing as DBListing  # noqa: F401  (re-exported)
from api.models import ListingTag as DBLT
from api.models import Rating as DBR
from api.models import Tag as DBTag
from api.models import UserListingCategory as DBC
from api.types.enums import CategoryName, GCurrency, GListingType


class ListingType_(ObjectType):
    class Meta:
        name = "Listing"

    id = ID(required=True)
    sourceUrl = String(required=True)
    title = String(required=True)
    priceUsd = Int()
    priceUah = Int()
    currency = GCurrency(required=True)
    rooms = Int()
    areaTotal = Float()
    areaLiving = Float()
    areaKitchen = Float()
    floor = Int()
    floorsTotal = Int()
    city = String(required=True)
    district = String()
    address = String()
    description = String()
    photoUrls = List(NonNull(String), required=True)
    listingType = GListingType(required=True)
    postedAt = DateTime()
    scrapedAt = DateTime(required=True)

    myComments = List(
        lambda: __import__("api.types.comment", fromlist=["CommentType"]).CommentType,
        required=True,
    )
    myTags = List(
        lambda: __import__("api.types.tag", fromlist=["TagType"]).TagType,
        required=True,
    )
    myRating = Int()
    myCategory = CategoryName()

    def resolve_sourceUrl(self, info):
        return self.source_url

    def resolve_priceUsd(self, info):
        return self.price_usd

    def resolve_priceUah(self, info):
        return self.price_uah

    def resolve_areaTotal(self, info):
        return self.area_total

    def resolve_areaLiving(self, info):
        return self.area_living

    def resolve_areaKitchen(self, info):
        return self.area_kitchen

    def resolve_floorsTotal(self, info):
        return self.floors_total

    def resolve_photoUrls(self, info):
        return self.photo_urls or []

    def resolve_listingType(self, info):
        return self.listing_type

    def resolve_postedAt(self, info):
        return self.posted_at

    def resolve_scrapedAt(self, info):
        return self.scraped_at

    def _user_id(self, info) -> int | None:
        return info.context.get("user_id")

    def resolve_myComments(self, info):
        uid = self._user_id(info)
        if uid is None:
            return []
        session = info.context["session"]
        return (
            session.execute(
                select(DBComment).where(
                    DBComment.user_id == uid, DBComment.listing_id == self.id
                )
            )
            .scalars()
            .all()
        )

    def resolve_myTags(self, info):
        uid = self._user_id(info)
        if uid is None:
            return []
        session = info.context["session"]
        return (
            session.execute(
                select(DBTag)
                .join(DBLT, DBLT.tag_id == DBTag.id)
                .where(DBLT.user_id == uid, DBLT.listing_id == self.id)
            )
            .scalars()
            .all()
        )

    def resolve_myRating(self, info):
        uid = self._user_id(info)
        if uid is None:
            return None
        session = info.context["session"]
        row = session.execute(
            select(DBR).where(DBR.user_id == uid, DBR.listing_id == self.id)
        ).scalar_one_or_none()
        return row.score if row else None

    def resolve_myCategory(self, info):
        uid = self._user_id(info)
        if uid is None:
            return None
        session = info.context["session"]
        row = session.execute(
            select(DBCat.name)
            .join(DBC, DBC.category_id == DBCat.id)
            .where(DBC.user_id == uid, DBC.listing_id == self.id)
        ).scalar_one_or_none()
        return row


class ListingConnection(ObjectType):
    nodes = List(NonNull(ListingType_), required=True)
    totalCount = Int(required=True)
    hasNextPage = Boolean(required=True)


class ListingFilter(graphene.InputObjectType):
    city = String()
    district = String()
    minPrice = Int()
    maxPrice = Int()
    currency = GCurrency()
    rooms = List(Int)
    listingType = GListingType()
    minArea = Float()
    maxArea = Float()
    hasTagIds = List(ID)
    categoryName = CategoryName()
