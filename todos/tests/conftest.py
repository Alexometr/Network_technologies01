import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from api import app
from database.connection import Settings
from models.events import Event
from models.users import User


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


async def init_db():
    test_settings = Settings()
    await test_settings.initialize_database()


@pytest.fixture(scope="session")
async def default_client():
    await init_db()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://app") as client:
        yield client
        # Очистка тестовых данных после прогона (по желанию можно закомментировать)
        await Event.find_all().delete()
        await User.find_all().delete()