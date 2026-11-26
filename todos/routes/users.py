from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from database.connection import Database, current_session
from models.users import User, UserSignIn

user_router = APIRouter(
    tags=["User"],
)

templates = Jinja2Templates(directory="templates/")
user_database = Database(User)


# Веб-интерфейс (Jinja2)
@user_router.get("/")
async def get_users_page(request: Request):
    users = await user_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "users": users,
            "current_user": current_session["user_email"]
        }
    )


@user_router.post("/web/signup")
async def web_sign_user_up(
    request: Request,
    user: User = Depends(User.as_form)
):
    user_exist = await User.find_one(User.email == user.email)
    if user_exist:
        users = await user_database.get_all()
        return templates.TemplateResponse(
            request=request,
            name="users.html",
            context={
                "users": users,
                "message": "Ошибка: пользователь с таким email уже существует!"
            }
        )
    await user_database.save(user)
    users = await user_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "users": users,
            "message": f"Пользователь {user.email} зарегистрирован! Теперь войдите в форму справа."
        }
    )


@user_router.post("/web/signin")
async def web_sign_user_in(
    request: Request,
    user: UserSignIn = Depends(UserSignIn.as_form)
):
    user_exist = await User.find_one(User.email == user.email)
    if user_exist and user_exist.password == user.password:
        # Сохраняем активного пользователя в оперативной памяти
        current_session["user_email"] = user.email
        return RedirectResponse(url="/todo", status_code=status.HTTP_303_SEE_OTHER)

    users = await user_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "users": users,
            "message": "Ошибка: неверный email или пароль."
        }
    )


@user_router.get("/web/logout")
async def web_logout():
    # Очищаем сессию в оперативной памяти
    current_session["user_email"] = None
    return RedirectResponse(url="/user/", status_code=status.HTTP_303_SEE_OTHER)


# API-методы для Swagger (JSON)
@user_router.post("/signup")
async def sign_user_up(user: User) -> dict:
    user_exist = await User.find_one(User.email == user.email)
    if user_exist:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with email provided exists already."
        )
    await user_database.save(user)
    return {"message": "User created successfully"}


@user_router.post("/signin")
async def sign_user_in(user: UserSignIn) -> dict:
    user_exist = await User.find_one(User.email == user.email)
    if not user_exist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with email does not exist."
        )
    if user_exist.password == user.password:
        return {"message": "User signed in successfully."}
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid details passed."
    )
