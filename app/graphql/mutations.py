import strawberry
from sqlalchemy.orm import Session
from strawberry.types import Info
from app.database.sqlalchemy import SessionLocal
from app.models.user import User
from app.schemas.user import UserSchema
from app.graphql.user_types import UserType, UserEvent, MutationType
from app.graphql.user_inputs import UserInput


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@strawberry.type
class Mutation:

    @strawberry.mutation
    def create_user(self, info: Info, data: UserInput) -> UserType:
        db = next(get_db())
        new_user = User(
            id=data.id, name=data.name, email=data.email,
            puesto=data.puesto, antiguedad=data.antiguedad, area=data.area
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        user_data = UserType.from_pydantic(UserSchema.model_validate(new_user))
        
        info.context["pubsub"].publish("USER_EVENTS", UserEvent(mutation=MutationType.CREATED, node=user_data))
        
        return user_data

    @strawberry.mutation
    def update_user(self, info: Info, id: int, data: UserInput) -> UserType:
        db = next(get_db())
        user = db.query(User).filter(User.id == id).first()
        if not user: raise Exception("User not found")

        user.name, user.email = data.name, data.email
        user.puesto, user.antiguedad, user.area = data.puesto, data.antiguedad, data.area
        db.commit()
        db.refresh(user)

        user_data = UserType.from_pydantic(UserSchema.model_validate(user))
        
        info.context["pubsub"].publish("USER_EVENTS", UserEvent(mutation=MutationType.UPDATED, node=user_data))
        
        return user_data

    @strawberry.mutation
    def delete_user(self, info: Info, id: int) -> bool:
        db = next(get_db())
        user = db.query(User).filter(User.id == id).first()
        if not user: return False

        user_deleted_data = UserType(id=id, name=user.name, email=user.email) 
        
        db.delete(user)
        db.commit()

        info.context["pubsub"].publish("USER_EVENTS", UserEvent(mutation=MutationType.DELETED, node=user_deleted_data))
        
        return True