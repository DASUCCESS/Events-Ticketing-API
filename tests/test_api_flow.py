import pytest

@pytest.mark.asyncio
async def test_full_flow_create_user_event_ticket(client):
    resp = await client.post(
        "/api/v1/users/",
        json={
            "name": "Bolaji Muhammed Luqman",
            "email": "bolaji.m.luqman+test@example.com",
            "latitude": 6.426986,
            "longitude": 3.428108,
        },
    )
    assert resp.status_code == 201
    user_id = resp.json()["id"]

    resp = await client.post(
        "/api/v1/events/",
        json={
            "title": "Test Event",
            "description": "Demo event",
            "start_time": "2025-11-05T09:00:00Z",
            "end_time": "2025-11-05T15:00:00Z",
            "total_tickets": 5,
            "address": "VI, Lagos",
            "latitude": 6.426986,
            "longitude": 3.428108,
        },
    )
    assert resp.status_code == 201
    event_id = resp.json()["id"]

    resp = await client.post(
        "/api/v1/tickets/",
        json={"user_id": user_id, "event_id": event_id},
    )
    assert resp.status_code == 201
    ticket = resp.json()
    assert ticket["status"] == "reserved"
    ticket_id = ticket["id"]

    resp = await client.post(f"/api/v1/tickets/{ticket_id}/pay")
    assert resp.status_code == 200
    assert resp.json()["status"] == "paid"

    resp = await client.get(f"/api/v1/tickets/?user_id={user_id}")
    assert resp.status_code == 200
    found = [t for t in resp.json() if t["id"] == ticket_id]
    assert found, "ticket should be in user history"
