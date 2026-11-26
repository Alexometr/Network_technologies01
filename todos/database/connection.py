from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional, Any, List
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from models.users import User
from models.events import Event
from model import Todo


class Settings(BaseSettings):
    DATABASE_URL: Optional[str] = None

    async def initialize_database(self):
        client = AsyncIOMotorClient(self.DATABASE_URL)
        await init_beanie(
            database=client["planner"],
            document_models=[Event, User, Todo]
        )

    class Config:
        env_file = ".env"


class Database:
    def __init__(self, model):
        self.model = model

    async def save(self, document) -> None:
        await document.create()
        return

    async def get(self, id: Any) -> Any:
        doc = await self.model.get(id)
        if doc:
            return doc
        return False

    async def get_all(self) -> List[Any]:
        docs = await self.model.find_all().to_list()
        return docs

    async def update(self, id: Any, body: BaseModel) -> Any:
        doc_id = id
        des_body = body.model_dump()
        des_body = {k: v for k, v in des_body.items() if v is not None}
        update_query = {"$set": {field: value for field, value in des_body.items()}}
        doc = await self.get(doc_id)
        if not doc:
            return False
        await doc.update(update_query)
        return doc

    async def delete(self, id: Any) -> bool:
        doc = await self.get(id)
        if not doc:
            return False
        await doc.delete()
        return True


# Хранение активной сессии в оперативной памяти сервера
current_session = {"user_email": None}
