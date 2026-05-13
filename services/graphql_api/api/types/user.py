from graphene import ID, ObjectType, String


class UserType(ObjectType):
    class Meta:
        name = "User"

    id = ID(required=True)
    email = String(required=True)
