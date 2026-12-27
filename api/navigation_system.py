from fastapi import APIRouter, Request

from models.navigation import NavigationConnectionConfig, NavigationStatus

navigation_routers = APIRouter()


@navigation_routers.post("/connect-navigation")
async def connect_navigation(config: NavigationConnectionConfig, request: Request):
    return {"is_connected": await request.app.state.navigation.connect(config)}


@navigation_routers.get("/get-navigation-status", response_model=NavigationStatus)
async def get_navigation_status(request: Request):
    return request.app.state.navigation.status()


@navigation_routers.post("/disconnect-navigation")
async def disconnect_navigation(request: Request):
    request.app.state.navigation.disconnect()
    return {"status": "disconnected"}
