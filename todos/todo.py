from beanie import PydanticObjectId
from fastapi import APIRouter, Path, HTTPException, status, Request, Depends
from fastapi.templating import Jinja2Templates
from database.connection import Database, current_session
from model import Todo

todo_router = APIRouter()
templates = Jinja2Templates(directory="templates/")
todo_database = Database(Todo)


@todo_router.post("/todo")
async def add_todo(
    request: Request,
    todo: Todo = Depends(Todo.as_form)
):
    user_email = current_session["user_email"]
    if not user_email:
        return templates.TemplateResponse(
            request=request,
            name="todo.html",
            context={"todos": [], "current_user": None}
        )

    todo.user_email = user_email
    await todo_database.save(todo)

    todos = await Todo.find(Todo.user_email == user_email).to_list()
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos, "current_user": user_email}
    )


@todo_router.get("/todo")
async def retrieve_todos(request: Request):
    user_email = current_session["user_email"]
    if user_email:
        todos = await Todo.find(Todo.user_email == user_email).to_list()
    else:
        todos = []

    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos, "current_user": user_email}
    )


@todo_router.get("/todo/{todo_id}")
async def get_single_todo(
    request: Request,
    todo_id: PydanticObjectId = Path(..., title="The ID of the todo to retrieve.")
):
    todo = await todo_database.get(todo_id)
    user_email = current_session["user_email"]
    if todo:
        return templates.TemplateResponse(
            request=request,
            name="todo.html",
            context={"todo": todo, "current_user": user_email}
        )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Todo with supplied ID doesn't exist",
    )
