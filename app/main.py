import asyncio
from typing import AsyncGenerator
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter
from app.graphql.schema import schema
from app.routers import users
from strawberry.subscriptions import GRAPHQL_WS_PROTOCOL
from fastapi.middleware.cors import CORSMiddleware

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

pubsub = SimplePubSub()


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

async def get_context():
    return {"pubsub": pubsub}

# REST
app.include_router(users.router)

# GraphQL
graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context,
    subscription_protocols=[GRAPHQL_WS_PROTOCOL]
)

app.include_router(graphql_app, prefix="/graphql")