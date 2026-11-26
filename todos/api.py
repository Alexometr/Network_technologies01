from fastapi import FastAPI
from database.connection import Settings
from routes.users import user_router
from routes.events import event_router
from todo import todo_router

app = FastAPI()
settings = Settings()

app.include_router(todo_router)  # <--- Вот эта строчка включает /todo
app.include_router(user_router, prefix="/user")
app.include_router(event_router, prefix="/event")


@app.on_event("startup")
async def init_db():
    await settings.initialize_database()
    print("Успешное асинхронное подключение к MongoDB через Beanie!")


@app.get("/")
async def welcome() -> dict:
    return {"message": "Hello world"}
