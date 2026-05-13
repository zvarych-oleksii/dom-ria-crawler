import graphene

from api.mutations.auth import Login, Register
from api.mutations.categories import ClearCategory, SetCategory
from api.mutations.comments import AddComment, DeleteComment, UpdateComment
from api.mutations.ratings import ClearRating, SetRating
from api.mutations.saved_searches import (
    CreateSavedSearch,
    DeleteSavedSearch,
    RunSavedSearch,
    UpdateSavedSearch,
)
from api.mutations.tags import AssignTag, CreateTag, UnassignTag


class Mutation(graphene.ObjectType):
    register = Register.Field()
    login = Login.Field()
    addComment = AddComment.Field()
    updateComment = UpdateComment.Field()
    deleteComment = DeleteComment.Field()
    createTag = CreateTag.Field()
    assignTag = AssignTag.Field()
    unassignTag = UnassignTag.Field()
    setRating = SetRating.Field()
    clearRating = ClearRating.Field()
    setCategory = SetCategory.Field()
    clearCategory = ClearCategory.Field()
    createSavedSearch = CreateSavedSearch.Field()
    updateSavedSearch = UpdateSavedSearch.Field()
    deleteSavedSearch = DeleteSavedSearch.Field()
    runSavedSearch = RunSavedSearch.Field()
