from fastapi import Form
from beanie import Document
from pydantic import BaseModel
from typing import List


class Todo(Document):
    item: str

    @classmethod
    def as_form(cls, item: str = Form(...)):
        return cls(item=item)

    class Settings:
        name = "todos"


class TodoItem(BaseModel):
    item: str
