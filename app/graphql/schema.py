import strawberry
from typing import Sequence, AsyncGenerator

from app.graphql.user_types import UserType, UserEvent
from app.graphql.resolvers import resolve_users, resolve_user
from app.graphql.mutations import Mutation


@strawberry.type
class Query:
    users: Sequence[UserType] = strawberry.field(resolver=resolve_users)
    user: UserType | None = strawberry.field(resolver=resolve_user)

@strawberry.type
class Subscription:
    @strawberry.subscription
    async def userEvents(self, info: strawberry.types.Info) -> AsyncGenerator[UserEvent, None]:
        async with info.context["pubsub"].subscribe("USER_EVENTS") as subscriber:
            async for event in subscriber:
                yield event

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    subscription=Subscription
)
