from fastapi import APIRouter, Request

from models.navigation import NavigationConnectionConfig, NavigationStatus
from utils.navigation import navigation

navigation_routers = APIRouter()


@navigation_routers.post("/connect-navigation")
async def connect_navigation(config: NavigationConnectionConfig, request: Request):
    return {"is_connected": await navigation.connect(config)}


@navigation_routers.get("/get-navigation-status", response_model=NavigationStatus)
async def get_navigation_status(request: Request):
    return navigation.status()


@navigation_routers.post("/disconnect-navigation")
async def disconnect_navigation(request: Request):
    navigation.disconnect()
    return {"status": "disconnected"}
