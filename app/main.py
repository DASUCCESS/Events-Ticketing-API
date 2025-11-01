from fastapi import FastAPI
from app.core.config import settings
from app.api.v1 import  users, events, tickets, for_you

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(users.router, prefix=settings.API_V1_STR)
app.include_router(events.router, prefix=settings.API_V1_STR)
app.include_router(tickets.router, prefix=settings.API_V1_STR)
app.include_router(for_you.router, prefix=settings.API_V1_STR)
