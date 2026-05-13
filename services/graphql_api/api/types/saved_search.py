from graphene import ID, DateTime, JSONString, ObjectType, String


class SavedSearchType(ObjectType):
    class Meta:
        name = "SavedSearch"

    id = ID(required=True)
    name = String(required=True)
    filters = JSONString(required=True)
    createdAt = DateTime(required=True)
    lastRunAt = DateTime()

    def resolve_createdAt(self, info):
        return self.created_at

    def resolve_lastRunAt(self, info):
        return self.last_run_at
