import pytest_asyncio
import httpx


BASE_URL = "http://127.0.0.1:8000"  


@pytest_asyncio.fixture
async def client():
    async with httpx.AsyncClient(base_url=BASE_URL) as ac:
        yield ac
