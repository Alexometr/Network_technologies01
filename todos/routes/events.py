from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.templating import Jinja2Templates
from database.connection import Database
from models.events import Event, EventUpdate

event_router = APIRouter(
    tags=["Event"]
)

templates = Jinja2Templates(directory="templates/")
event_database = Database(Event)


# Веб-интерфейс (Jinja2)
@event_router.get("/")
async def retrieve_all_events(request: Request):
    events = await event_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"events": events}
    )


@event_router.post("/")
async def create_event_from_form(
    request: Request,
    new_event: Event = Depends(Event.as_form)
):
    await event_database.save(new_event)
    events = await event_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"events": events}
    )


# API-методы для Swagger (JSON)
@event_router.post("/new")
async def create_event(body: Event) -> dict:
    await event_database.save(body)
    return {"message": "Event created successfully"}


@event_router.get("/{id}", response_model=Event)
async def retrieve_event(id: PydanticObjectId) -> Event:
    event = await event_database.get(id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event with supplied ID does not exist"
        )
    return event


@event_router.put("/{id}", response_model=Event)
async def update_event(id: PydanticObjectId, body: EventUpdate) -> Event:
    updated_event = await event_database.update(id, body)
    if not updated_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event with supplied ID does not exist"
        )
    return updated_event


@event_router.delete("/{id}")
async def delete_event(id: PydanticObjectId) -> dict:
    event = await event_database.delete(id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event with supplied ID does not exist"
        )
    return {"message": "Event deleted successfully."}
