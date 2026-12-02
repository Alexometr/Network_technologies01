from beanie import PydanticObjectId
from fastapi import APIRouter, Path, HTTPException, status, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from database.connection import Database, current_session
from model import Todo

todo_router = APIRouter()
templates = Jinja2Templates(directory="templates/")
todo_database = Database(Todo)


@todo_router.get("/todo")
async def retrieve_todos(request: Request):
    user_email = current_session["user_email"]
    todos = await Todo.find(Todo.user_email == user_email).to_list() if user_email else []
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todos, "current_user": user_email}
    )


@todo_router.post("/todo")
async def add_todo(request: Request, todo: Todo = Depends(Todo.as_form)):
    user_email = current_session["user_email"]
    if user_email:
        todo.user_email = user_email
        await todo_database.save(todo)
    return RedirectResponse(url="/todo", status_code=status.HTTP_303_SEE_OTHER)


@todo_router.post("/todo/delete/{todo_id}")
async def delete_todo_web(todo_id: PydanticObjectId):
    await todo_database.delete(todo_id)
    return RedirectResponse(url="/todo", status_code=status.HTTP_303_SEE_OTHER)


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
            context={"todo": todo, "current_user": current_session["user_email"]}
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
