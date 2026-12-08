from beanie import PydanticObjectId
from fastapi import APIRouter, Path, HTTPException, status, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import List
from database.connection import Database, current_session
from model import Todo, TodoItem

todo_router = APIRouter(tags=["Todo"])
templates = Jinja2Templates(directory="templates/")
todo_database = Database(Todo)


# ==========================================
# ЧАСТЬ 1: Веб-интерфейс (HTML-шаблоны Jinja2)
# ==========================================

@todo_router.get("/todo")
async def retrieve_todos_web(request: Request):
    user_email = current_session["user_email"]
    todos = await Todo.find(Todo.user_email == user_email).to_list() if user_email else []
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos, "current_user": user_email}
    )


@todo_router.post("/todo")
async def add_todo_web(request: Request, todo: Todo = Depends(Todo.as_form)):
    user_email = current_session["user_email"]
    if user_email:
        todo.user_email = user_email
        await todo_database.save(todo)
    return RedirectResponse(url="/todo", status_code=status.HTTP_303_SEE_OTHER)


@todo_router.post("/todo/delete/{todo_id}")
async def delete_todo_web(todo_id: PydanticObjectId):
    await todo_database.delete(todo_id)
    return RedirectResponse(url="/todo", status_code=status.HTTP_303_SEE_OTHER)


# ==========================================
# ЧАСТЬ 2: API-методы для Swagger (чистый JSON)
# ==========================================

@todo_router.post("/todo/new")
async def add_todo_api(todo: TodoItem) -> dict:
    new_todo = Todo(item=todo.item, user_email=current_session["user_email"])
    await todo_database.save(new_todo)
    return {"message": "Todo added successfully."}


@todo_router.get("/todo/all", response_model=List[Todo])
async def retrieve_todos_api() -> List[Todo]:
    return await todo_database.get_all()


@todo_router.get("/todo/{todo_id}", response_model=Todo)
async def get_single_todo_api(
    todo_id: PydanticObjectId = Path(..., title="The ID of the todo to retrieve.")
) -> Todo:
    todo = await todo_database.get(todo_id)
    if todo:
        return todo
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Todo with supplied ID doesn't exist",
    )


@todo_router.delete("/todo/{todo_id}")
async def delete_single_todo_api(todo_id: PydanticObjectId) -> dict:
    deleted = await todo_database.delete(todo_id)
    if deleted:
        return {"message": "Todo deleted successfully."}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Todo with supplied ID doesn't exist",
    )
