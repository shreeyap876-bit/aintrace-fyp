"""Health check, used by the landing page and by Docker."""

from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from app.database import database_is_up

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: str
    database: str


@router.get("/health")
def health(response: Response) -> Health:
    if database_is_up():
        return Health(status="ok", database="ok")
    # 503 tells Docker and the frontend that the API is running but not usable yet
    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return Health(status="degraded", database="unavailable")
