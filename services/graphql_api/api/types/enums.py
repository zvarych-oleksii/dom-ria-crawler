import graphene

from common.messages import Currency, ListingType

GListingType = graphene.Enum.from_enum(ListingType)
GCurrency = graphene.Enum.from_enum(Currency)


class CategoryName(graphene.Enum):
    FAVORITE = "FAVORITE"
    VIEWED = "VIEWED"
    NOT_INTERESTED = "NOT_INTERESTED"


class ListingOrderBy(graphene.Enum):
    SCRAPED_AT_DESC = "scraped_at_desc"
    PRICE_ASC = "price_asc"
    PRICE_DESC = "price_desc"
    AREA_DESC = "area_desc"
