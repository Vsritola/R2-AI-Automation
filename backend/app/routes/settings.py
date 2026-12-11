"""Settings route endpoint."""

from fastapi import APIRouter

from backend.app.version import API_VERSION

router = APIRouter(tags=["settings"])


@router.get("/settings")
async def get_settings():
    return {"api_version": API_VERSION, "settings": {}}


@router.post("/settings")
async def update_settings(settings: dict):
    return {"api_version": API_VERSION, "settings": settings}
