from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, RedirectResponse

from config import settings

router_pages = APIRouter()


@router_pages.get("/hardware-defaults")
async def hardware_defaults():
    return {
        "tms_port": settings.TMS_PORT,
        "trigger_port": settings.TRIGGER_PORT,
        "trigger_baudrate": settings.TRIGGER_BAUDRATE,
        "navigation_host": settings.NAVIGATION_HOST,
        "navigation_port": settings.NAVIGATION_PORT,
    }


@router_pages.get("/")
async def init():
    return RedirectResponse(
        url="/config",
    )


@router_pages.get("/config")
async def read_config(request: Request):
    if not request.app.state.experiment["is_running"]:
        return FileResponse("frontend/pages/configExp/index.html")
    return RedirectResponse(
        url="/monitor",
    )


@router_pages.get("/monitor")
async def read_monitor(request: Request):
    if request.app.state.experiment["is_running"]:
        return FileResponse("frontend/pages/monitor/index.html")
    return RedirectResponse(
        url="/config",
    )


@router_pages.get("/experiment", name="read_monitor")
async def read_experiment(request: Request):
    return FileResponse("frontend/pages/experiment/index.html")
