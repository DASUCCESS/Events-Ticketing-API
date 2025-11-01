import pytest

@pytest.mark.asyncio
async def test_for_you_with_user_location(client):
    resp = await client.post(
        "/api/v1/users/",
        json={
            "name": "Geo User",
            "email": "geouser@example.com",
            "latitude": 6.4269,
            "longitude": 3.4281,
        },
    )
    assert resp.status_code == 201
    user_id = resp.json()["id"]

    resp = await client.post(
        "/api/v1/events/",
        json={
            "title": "Nearby Event",
            "description": "Close to user",
            "start_time": "2025-11-05T09:00:00Z",
            "end_time": "2025-11-05T15:00:00Z",
            "total_tickets": 10,
            "address": "VI, Lagos",
            "latitude": 6.4270,
            "longitude": 3.4283,
        },
    )
    assert resp.status_code == 201

    resp = await client.get(f"/api/v1/for-you/?user_id={user_id}&radius_m=5000")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
