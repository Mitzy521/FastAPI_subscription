import asyncio
from typing import AsyncGenerator
import strawberry
from app.graphql.user_types import UserEvent

class SimplePubSub:
    def __init__(self):
        self.subscribers = {}

    def publish(self, channel: str, event):
        if channel in self.subscribers:
            for queue in self.subscribers[channel]:
                queue.put_nowait(event)

    def subscribe(self, channel: str):
        class Subscriber:
            def __init__(self, parent, channel):
                self.parent = parent
                self.channel = channel
                self.queue = asyncio.Queue()
            async def __aenter__(self):
                self.parent.subscribers.setdefault(self.channel, []).append(self.queue)
                return self
            async def __aexit__(self, *args):
                self.parent.subscribers[self.channel].remove(self.queue)
            def __aiter__(self): return self
            async def __anext__(self): return await self.queue.get()

        return Subscriber(self, channel)

pubsub_instance = SimplePubSub()

@strawberry.type
class Subscription:
    @strawberry.subscription
    async def user_events(self, info: strawberry.types.Info) -> AsyncGenerator[UserEvent, None]:
        async with info.context["pubsub"].subscribe("USER_EVENTS") as subscriber:
            async for event in subscriber:
                yield event