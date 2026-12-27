from fastapi import APIRouter, Request

from models import tms_models

tms_routers = APIRouter()


@tms_routers.get("/ports-tms")
async def get_ports_tms(request: Request):
    return request.app.state.tms.available_ports()


@tms_routers.get("/get-connection-tms", name="get_ports_tms")
async def get_tms_connection(request: Request):
    tms = request.app.state.tms
    return tms_models.TmsStatusConnection(is_connected=tms.is_connected, port=tms.port)


@tms_routers.post("/connect-tms")
async def connect_tms(config: tms_models.TmsConnection, request: Request):
    return await request.app.state.tms.connect(config.port, config.port_name)


@tms_routers.get("/get-tms-status")
async def get_tms_status(request: Request):
    return {"is_active": request.app.state.experiment["tms"]}


@tms_routers.post("/enable-tms")
async def enable_tms(config: tms_models.TmsEnableConfig, request: Request):
    request.app.state.experiment["tms"] = config.enable
    await request.app.state.tms.enable(config.enable)
    return {"status": "ok"}


@tms_routers.post("/set-tms-intensity")
async def set_tms_intensity(config: dict, request: Request):
    intensity = config.get("intensity", 50)
    intensity = max(0, min(100, int(intensity)))
    request.app.state.experiment["tms_intensity"] = intensity
    await request.app.state.tms.set_intensity(intensity)
    return {"status": "ok", "intensity": intensity}
