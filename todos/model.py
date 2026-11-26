from fastapi import Form
from beanie import Document
from pydantic import BaseModel
from typing import Optional


class Todo(Document):
    item: str
    user_email: Optional[str] = None

    @classmethod
    def as_form(cls, item: str = Form(...)):
        return cls(item=item)

    class Settings:
        name = "todos"


class TodoItem(BaseModel):
    item: str
