import httpx
import pytest
from models.events import Event


@pytest.fixture(scope="module")
async def mock_event() -> Event:
    new_event = Event(
        title="FastAPI Book Launch",
        image="https://linktomyimage.com",
        description="We will be discussing the contents of the FastAPI book",
        tags=["python", "fastapi", "book"],
        location="Google Meet"
    )
    await Event.insert_one(new_event)
    yield new_event


@pytest.mark.asyncio
async def test_get_events(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    response = await default_client.get("/event/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.get(url)

    assert response.status_code == 200
    assert response.json()["title"] == mock_event.title


@pytest.mark.asyncio
async def test_post_event(default_client: httpx.AsyncClient) -> None:
    payload = {
        "title": "New Test Event",
        "image": "https://linktomyimage.com",
        "description": "Testing POST endpoint",
        "tags": ["test"],
        "location": "Online"
    }
    response = await default_client.post("/event/new", json=payload)

    assert response.status_code == 200
    assert response.json() == {"message": "Event created successfully"}


@pytest.mark.asyncio
async def test_update_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    test_payload = {"title": "Updated FastAPI Event"}
    url = f"/event/{str(mock_event.id)}"

    response = await default_client.put(url, json=test_payload)

    assert response.status_code == 200
    assert response.json()["title"] == test_payload["title"]


@pytest.mark.asyncio
async def test_delete_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.delete(url)

    assert response.status_code == 200
    assert response.json() == {"message": "Event deleted successfully."}