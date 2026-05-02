import strawberry
import enum
from strawberry.experimental.pydantic import type as pydantic_type
from app.schemas.user import UserSchema

@enum.unique
class MutationType(enum.Enum):
    CREATED = "CREATED"
    UPDATED = "UPDATED"
    DELETED = "DELETED"

@pydantic_type(model=UserSchema, all_fields=True)
class UserType:
    pass

@strawberry.type
class UserEvent:
    mutation: MutationType
    node: UserType | None