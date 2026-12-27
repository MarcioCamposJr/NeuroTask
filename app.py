import uvicorn
from fastapi import FastAPI, WebSocket
from starlette.staticfiles import StaticFiles

from api.experiment_config import config_routers
from api.navigation_system import navigation_routers
from api.pages import router_pages
from api.tms_system import tms_routers
from api.trigger_system import trigger_routers
from config import settings
from hardware.navigation.interface import NavigationSystem
from hardware.navigation.invesalius import InVesaliusNavigation
from hardware.tms.interface import TMSDevice
from hardware.tms.magventure import MagVentureTMS
from hardware.triggers.arduino import ArduinoConnection
from hardware.triggers.interface import TriggerDevice

app = FastAPI()
app.state.recording = None
tms_drivers = {"magventure": MagVentureTMS}
trigger_drivers = {"arduino": ArduinoConnection}
navigation_drivers = {"invesalius": InVesaliusNavigation}

app.state.tms: TMSDevice = tms_drivers[settings.TMS_DRIVER]()
app.state.trigger: TriggerDevice = trigger_drivers[settings.TRIGGER_DRIVER]()
app.state.navigation: NavigationSystem = navigation_drivers[
    settings.NAVIGATION_DRIVER
]()

app.state.experiment = {
    "trial_list": [],
    "current_step": 0,
    "is_running": False,
    "color": "gray",
    "instruction": "Aguarde",
    "tms": False,
}

clients: set[WebSocket] = set()

app.mount("/static", StaticFiles(directory="frontend/pages"), name="static")
app.mount("/utils", StaticFiles(directory="frontend/shared"), name="utils")
app.mount("/assets", StaticFiles(directory="frontend/assets"), name="assets")

app.include_router(router_pages)
app.include_router(config_routers)
app.include_router(trigger_routers)
app.include_router(tms_routers)
app.include_router(navigation_routers)


if __name__ == "__main__":
    uvicorn.run("app:app", host=settings.IP, port=settings.PORT, reload=settings.DEV)
