from fastapi import APIRouter, Request

from models import trigger_models

trigger_routers = APIRouter()


@trigger_routers.get("/ports-trigger")
async def get_ports(request: Request):
    return request.app.state.trigger.available_ports()


@trigger_routers.post("/connect-trigger")
async def try_connect(config: trigger_models.TriggerConfig, request: Request):
    return request.app.state.trigger.connect(config.port, config.boudrate)


@trigger_routers.get("/get-connection-trigger")
async def get_connection(request: Request):
    return await request.app.state.trigger.status()
