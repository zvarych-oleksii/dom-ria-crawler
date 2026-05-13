from graphene import ID, ObjectType, String


class TagType(ObjectType):
    class Meta:
        name = "Tag"

    id = ID(required=True)
    name = String(required=True)
