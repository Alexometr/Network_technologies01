from beanie import PydanticObjectId
from fastapi import APIRouter, Path, HTTPException, status, Request, Depends
from fastapi.templating import Jinja2Templates
from database.connection import Database
from model import Todo

todo_router = APIRouter()
templates = Jinja2Templates(directory="templates/")
todo_database = Database(Todo)


@todo_router.post("/todo")
async def add_todo(
    request: Request,
    todo: Todo = Depends(Todo.as_form)
):
    await todo_database.save(todo)
    todos = await todo_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos}
    )


@todo_router.get("/todo")
async def retrieve_todos(request: Request):
    todos = await todo_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos}
    )


@todo_router.get("/todo/{todo_id}")
async def get_single_todo(
    request: Request,
    todo_id: PydanticObjectId = Path(..., title="The ID of the todo to retrieve.")
):
    todo = await todo_database.get(todo_id)
    if todo:
        return templates.TemplateResponse(
            request=request,
            name="todo.html",
            context={"todo": todo}
        )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Todo with supplied ID doesn't exist",
    )
