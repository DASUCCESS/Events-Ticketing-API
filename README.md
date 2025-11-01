# Events / Ticketing API (FastAPI + PostGIS + Celery)

This is the backend assessment I built.

The original task was to build events, tickets, and a “for-you” endpoint. While implementing it I realised something very simple: you cannot reserve a ticket or fetch events “for a user” if there is no user in the system. Because of that I added a small **Users** module and I linked everything together:

- a **User** can optionally store `latitude` / `longitude`
- an **Event** is stored with a real geospatial point (PostGIS)
- a **Ticket** always belongs to a **User** and an **Event**
- the **For You** endpoint can work with either direct coordinates or a user’s saved location

That is why you will see more endpoints than the bare minimum — it was necessary to make the flow real and testable.


## 1. Folder Structure (what is in this repo)

This is what I currently have:

```text
backend-assessment/
├── alembic/
│   ├── env.py
│   └── versions/
│       ├── c9036f14843f_init_models.py
│       └── 20251031_add_user_location.py
├── app/
│   ├── main.py
│   ├── api/
│   │   └── v1/
│   │       ├── events.py
│   │       ├── tickets.py
│   │       ├── users.py
│   │       └── for_you.py
│   ├── core/        # settings, config
│   ├── db/          # async session, base
│   ├── models/      # user, event, ticket
│   ├── schemas/     # pydantic models
│   ├── services/    # business logic for users/events/tickets
│   └── tasks/       # celery_app.py + tickets.py + __init__.py
├── tests/
│   ├── conftest.py
│   ├── test_api_flow.py
│   ├── test_for_you.py
│   └── test_tickets.py
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
└── .env  (local)
````

So everything is already split cleanly: API layer, services, models, tasks, tests, and migrations.


## 2. What I built

1. **Users** (`/api/v1/users/`) – I added this so I can link tickets to people and so the recommendation endpoint can read the user’s location.
2. **Events** (`/api/v1/events/`) – create/list + geospatial “nearby”.
3. **Tickets** (`/api/v1/tickets/`) – reserve, pay, and also get **user ticket history**.
4. **For You** (`/api/v1/for-you/`) – can work with `(lat, lon)` or with `user_id`.
5. **Celery + Redis** – to expire unpaid tickets after N seconds.
6. **PostGIS** – to store event location properly and query by distance.


## 3. How to run it (Docker)

This is the fastest path.

1. Make sure **Docker Desktop** is running.

2. From the project root:

   ```bash
   docker compose up --build
   ```

3. The `api` container will:

   * wait for Postgres
   * run `alembic upgrade head`
   * start FastAPI on `0.0.0.0:8000`

4. Open the docs:

   * [http://localhost:8000/docs](http://localhost:8000/docs)

5. In another terminal you can watch Celery:

   ```bash
   docker compose logs -f worker
   ```

**What Docker starts:**

* `db` – Postgres with PostGIS (image: `postgis/postgis:16-3.4`)
* `redis` – Celery broker / backend
* `api` – FastAPI app (`app/main.py`)
* `worker` – Celery worker that listens to queue `tickets`

All required environment variables are already inside `docker-compose.yml`:

```yaml
DATABASE_URL=postgresql+asyncpg://postgres:...@db:5432/events_db
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
TICKET_EXPIRATION_SECONDS=120
```

So you don’t have to set them manually for Docker.


## 4. How to run it locally (without Docker)

If someone wants to run it on their machine directly:

1. Create and activate venv:

   ```bash
   python -m venv venv
   source venv/Scripts/activate   # Windows Git Bash
   pip install -r requirements.txt
   ```

2. Make sure you already have:

   * Postgres running
   * Redis running

3. Create `.env` in project root:

   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/events_db
   CELERY_BROKER_URL=redis://localhost:6379/0
   CELERY_RESULT_BACKEND=redis://localhost:6379/0
   TICKET_EXPIRATION_SECONDS=120
   ```

4. Run migrations:

   ```bash
   alembic upgrade head
   ```

5. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

6. In another terminal, start the Celery worker:

   ```bash
   celery -A app.celery_app.celery_app worker --loglevel=info -Q tickets
   ```

If step 6 is skipped, ticket creation will work but auto-expiration will not run.


## 5. Endpoints (what is available)

### 5.1 Users

I added this to make the whole flow real.

```text
POST   /api/v1/users/
GET    /api/v1/users/
GET    /api/v1/users/{id}
PATCH  /api/v1/users/{id}
```

**Create user – sample**

```http
POST /api/v1/users/
Content-Type: application/json

{
  "name": "Bolaji Muhammed Luqman",
  "email": "bolaji@example.com",
  "latitude": 6.426986,
  "longitude": 3.428108
}
```

### 5.2 Events

```text
POST  /api/v1/events/                   -> create event (with lat/lon)
GET   /api/v1/events/                   -> list all events
GET   /api/v1/events/nearby?...         -> events around a point
```

**Create event – sample**

```http
POST /api/v1/events/
Content-Type: application/json

{
  "title": "Lagos Tech Fest 2025",
  "description": "Annual developer and startup event in VI.",
  "start_time": "2025-11-05T09:00:00Z",
  "end_time": "2025-11-05T15:00:00Z",
  "total_tickets": 100,
  "address": "Landmark Event Centre, Victoria Island, Lagos",
  "latitude": 6.426986,
  "longitude": 3.428108
}
```

I store the location as **PostGIS Geography(POINT, 4326)** but I always return it back as `latitude` and `longitude`.

### 5.3 Tickets

```text
POST  /api/v1/tickets/                  -> reserve ticket
POST  /api/v1/tickets/{ticket_id}/pay   -> pay ticket
GET   /api/v1/tickets/?user_id=1        -> ticket history for user
```

**Reserve – sample**

```http
POST /api/v1/tickets/
Content-Type: application/json

{
  "user_id": 1,
  "event_id": 1
}
```

On reservation I:

1. check event exists
2. check it is not sold out
3. create ticket with `status="reserved"`
4. increase `event.tickets_sold`
5. queue Celery task to expire after `TICKET_EXPIRATION_SECONDS`

**Pay – sample**

```http
POST /api/v1/tickets/5/pay
```

**History – sample**

```http
GET /api/v1/tickets/?user_id=1
```

I added this endpoint so that the reviewer can easily confirm that a ticket moved from `reserved` → `expired` after 2 minutes.

### 5.4 For You

```text
GET /api/v1/for-you/?lat=6.42&lon=3.42&radius_m=5000
GET /api/v1/for-you/?user_id=1&radius_m=5000
```

* if `(lat,lon)` is provided → search by that point
* else if `user_id` is provided → load user → use user’s stored coords
* else → 400


## 6. Celery auto-expiration (what I did)

The requirement said: *“If a reserved ticket is not paid for within 2 minutes, it should automatically expire.”*

Here is the flow I implemented:

1. In `app/services/tickets_service.py` (in `reserve_ticket`) I send a delayed task:

   ```python
   celery_app.send_task(
       "app.tasks.tickets.expire_ticket",
       args=[ticket.id],
       countdown=settings.TICKET_EXPIRATION_SECONDS,
   )
   ```

2. In `app/tasks/tickets.py` I defined the actual Celery task:

   * open async session
   * load ticket
   * if still `reserved` → mark `expired`
   * decrement `event.tickets_sold`
   * commit

3. To make Celery actually **see** that task I did two things:

   ```python
   # app/tasks/__init__.py
   from . import tickets
   ```

   and

   ```python
   # app/celery_app.py
   celery_app.autodiscover_tasks(["app.tasks"])
   import app.tasks
   ```

Without those two lines the worker started, but no task was registered.

**How to check it works:**

1. `POST /api/v1/tickets/` with `user_id` and `event_id`
2. wait 120 seconds
3. `GET /api/v1/tickets/?user_id=1`
4. ticket status should now be `expired`
5. in `docker compose logs -f worker` you should see the task execution


## 7. Tests (how to run)

I created a `tests/` folder:

```text
tests/
├── conftest.py
├── test_api_flow.py
├── test_for_you.py
└── test_tickets.py
```

To run them:

```bash
pytest
```

What these tests do (summary):

* **`test_api_flow.py`** – hits user → event → ticket in order
* **`test_for_you.py`** – checks the geospatial/“for you” endpoint
* **`test_tickets.py`** – basic check on tickets
* **`conftest.py`** – test client + event loop setup

These are lightweight API tests. For full Celery timing tests I would normally mock or lower the expiration time.

---

## 8. Important URLs

* Swagger: **[http://localhost:8000/docs](http://localhost:8000/docs)**
* List events: **GET [http://localhost:8000/api/v1/events/](http://localhost:8000/api/v1/events/)**
* List users: **GET [http://localhost:8000/api/v1/users/](http://localhost:8000/api/v1/users/)**
* Ticket history: **GET [http://localhost:8000/api/v1/tickets/?user_id=1](http://localhost:8000/api/v1/tickets/?user_id=1)**
* For you (coords): **GET [http://localhost:8000/api/v1/for-you/?lat=6.426986&lon=3.428108](http://localhost:8000/api/v1/for-you/?lat=6.426986&lon=3.428108)**


## 9. Short summary

* I used FastAPI, async SQLAlchemy, PostGIS, Celery, and Redis.
* I added **users** because tickets and recommendations need a user.
* I made tickets **auto-expire** using Celery after 2 minutes (configurable).
* I exposed **user ticket history** so the reviewer can see the status change.
* Everything is **dockerised** and starts with one command.
* Tests are in `tests/` and can be run with `pytest`.
