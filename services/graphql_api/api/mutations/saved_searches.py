from datetime import datetime, timezone

from graphene import ID, Boolean, Mutation, String
from graphql import GraphQLError

from api.auth import login_required
from api.models import SavedSearch
from api.publisher import publish_scrape_request
from api.types.listing import ListingFilter
from api.types.saved_search import SavedSearchType
from common.messages import ListingType, ScrapeFilters, ScrapeRequest


def _to_scrape_filters(filters: dict) -> ScrapeFilters:
    return ScrapeFilters(
        city=filters.get("city"),
        district=filters.get("district"),
        listing_type=ListingType(filters.get("listingType", "SALE")),
        rooms=filters.get("rooms"),
        min_price=filters.get("minPrice"),
        max_price=filters.get("maxPrice"),
    )


class CreateSavedSearch(Mutation):
    class Arguments:
        name = String(required=True)
        filters = ListingFilter(required=True)

    Output = SavedSearchType

    @login_required
    def mutate(root, info, name, filters):
        session = info.context["session"]
        ss = SavedSearch(
            user_id=info.context["user_id"],
            name=name,
            filters=dict(filters),
        )
        session.add(ss)
        session.flush()
        return ss


class UpdateSavedSearch(Mutation):
    class Arguments:
        id = ID(required=True)
        name = String()
        filters = ListingFilter()

    Output = SavedSearchType

    @login_required
    def mutate(root, info, id, name=None, filters=None):
        session = info.context["session"]
        ss = session.get(SavedSearch, int(id))
        if ss is None or ss.user_id != info.context["user_id"]:
            raise GraphQLError("FORBIDDEN")
        if name is not None:
            ss.name = name
        if filters is not None:
            ss.filters = dict(filters)
        return ss


class DeleteSavedSearch(Mutation):
    class Arguments:
        id = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, id):
        session = info.context["session"]
        ss = session.get(SavedSearch, int(id))
        if ss is None or ss.user_id != info.context["user_id"]:
            raise GraphQLError("FORBIDDEN")
        session.delete(ss)
        return True


class RunSavedSearch(Mutation):
    class Arguments:
        id = ID(required=True)

    Output = Boolean

    @login_required
    def mutate(root, info, id):
        session = info.context["session"]
        ss = session.get(SavedSearch, int(id))
        if ss is None or ss.user_id != info.context["user_id"]:
            raise GraphQLError("FORBIDDEN")
        req = ScrapeRequest(
            saved_search_id=ss.id,
            user_id=ss.user_id,
            filters=_to_scrape_filters(ss.filters),
        )
        publish_scrape_request(req)
        ss.last_run_at = datetime.now(tz=timezone.utc)
        return True
