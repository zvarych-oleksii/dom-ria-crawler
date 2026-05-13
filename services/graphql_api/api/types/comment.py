from graphene import ID, DateTime, ObjectType, String


class CommentType(ObjectType):
    class Meta:
        name = "Comment"

    id = ID(required=True)
    body = String(required=True)
    createdAt = DateTime(required=True)
    updatedAt = DateTime(required=True)
    listingId = ID(required=True)

    def resolve_createdAt(self, info):
        return self.created_at

    def resolve_updatedAt(self, info):
        return self.updated_at

    def resolve_listingId(self, info):
        return self.listing_id
