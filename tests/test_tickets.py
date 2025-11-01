import pytest


@pytest.mark.asyncio
async def test_get_events_ok(client):
    resp = await client.get("/api/v1/events/")
    assert resp.status_code == 200
