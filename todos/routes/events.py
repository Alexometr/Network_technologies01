from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
from database.connection import Database
from models.events import Event, EventUpdate
from models.users import User

event_router = APIRouter(tags=["Event"])
templates = Jinja2Templates(directory="templates/")
event_database = Database(Event)
user_database = Database(User)


# --- Веб-интерфейс (Jinja2) ---
@event_router.get("/")
async def retrieve_all_events(request: Request):
    events = await event_database.get_all()
    users = await user_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"events": events, "users": users}
    )


@event_router.post("/")
async def create_event_from_form(
    new_event: Event = Depends(Event.as_form),
    user_id: Optional[str] = Form(None)
):
    await event_database.save(new_event)
    if user_id:
        user = await user_database.get(PydanticObjectId(user_id))
        if user:
            if user.events is None:
                user.events = []
            user.events.append(new_event)
            await user.save()
    return RedirectResponse(url="/event/", status_code=status.HTTP_303_SEE_OTHER)


@event_router.post("/web/edit/{id}")
async def edit_event_web(
    id: PydanticObjectId,
    title: str = Form(...),
    description: str = Form(...)
):
    update_data = EventUpdate(title=title, description=description)
    await event_database.update(id, update_data)
    return RedirectResponse(url="/event/", status_code=status.HTTP_303_SEE_OTHER)


@event_router.post("/web/delete/{id}")
async def delete_event_web(id: PydanticObjectId):
    await event_database.delete(id)
    return RedirectResponse(url="/event/", status_code=status.HTTP_303_SEE_OTHER)


# --- API-методы для Swagger (JSON) ---
@event_router.post("/new")
async def create_event(body: Event) -> dict:
    await event_database.save(body)
    return {"message": "Event created successfully"}


@event_router.get("/{id}", response_model=Event)
async def retrieve_event(id: PydanticObjectId) -> Event:
    event = await event_database.get(id)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event


@event_router.put("/{id}", response_model=Event)
async def update_event(id: PydanticObjectId, body: EventUpdate) -> Event:
    updated_event = await event_database.update(id, body)
    if not updated_event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return updated_event


@event_router.delete("/{id}")
async def delete_event(id: PydanticObjectId) -> dict:
    event = await event_database.delete(id)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return {"message": "Event deleted successfully."}
