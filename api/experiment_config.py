from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
    Request,
    WebSocket,
    WebSocketDisconnect,
)

from core.protocol import load_defaults, save_defaults
from core.session import Session
from experiments import PARADIGMS
from models import experiment

config_routers = APIRouter()


@config_routers.get("/default-config")
async def get_default_config():
    return load_defaults()


@config_routers.post("/validate-protocol")
async def validate_protocol(config: experiment.ExperimentConfig):
    if config.task_type not in PARADIGMS:
        raise HTTPException(422, "Unsupported paradigm")
    return config


@config_routers.post("/set-config")
async def set_config(
    config: experiment.ExperimentConfig,
    request: Request,
    background_tasks: BackgroundTasks,
):
    if not request.app.state.experiment["is_running"]:
        prepare = PARADIGMS.get(config.task_type)
        if prepare is None:
            raise HTTPException(status_code=422, detail="Unsupported task_type")
        run = prepare(config)
        save_defaults(config)
        session = Session(config, request.app)
        request.app.state.experiment.update(
            is_running=True,
            status=experiment.ExperimentStatus.running,
            current_step=0,
            total_trial=config.num_trials,
        )
        background_tasks.add_task(session.execute, run, request.app)
        return {
            "message": "Experiment started in the background",
            "session_id": session.path.name,
        }
    raise HTTPException(409, "A session is already running")


@config_routers.get("/state-exp")
async def get_state_exp(request: Request):
    exp_state = request.app.state.experiment
    if exp_state.get("is_running"):
        return experiment.ExperimentState(
            idx_trial=exp_state.get("current_step", 0),
            total_trial=exp_state.get("total_trial", 0),
            time_remaining=exp_state.get("time_remaining", 0),
            time_remaining_trial=exp_state.get("remaining_duration", 0),
            is_running=True,
            status=exp_state.get("status", experiment.ExperimentStatus.finished),
        )

    return experiment.ExperimentState(
        idx_trial=0,
        total_trial=0,
        time_remaining=0,
        time_remaining_trial=0,
        is_running=False,
        status=experiment.ExperimentStatus.finished,
    )


@config_routers.get("/stimulus-exp", name="set_stimulus")
async def get_stimulus(request: Request):
    exp_state = request.app.state.experiment
    return experiment.ExperimentStimulus(
        is_running=exp_state.get("is_running", False),
        color=exp_state.get("color", "gray"),
        instruction=exp_state.get("instruction", ""),
        phase=exp_state.get("phase", "rest"),
        visual=exp_state.get("visual", "hands"),
        target=exp_state.get("target", 0),
    )


@config_routers.post("/status-exp", name="set_stimulus")
async def set_experiment_status(status: experiment.StatusPayload, request: Request):
    if request.app.state.experiment["is_running"]:
        status = status.status
        if (
            status == experiment.ExperimentStatus.paused
            and request.app.state.experiment["status"]
            == experiment.ExperimentStatus.paused
        ):
            if request.app.state.recording:
                request.app.state.recording.event("resume_requested")
            request.app.state.experiment["status"] = experiment.ExperimentStatus.running
            return

        if request.app.state.recording:
            request.app.state.recording.event(status.value + "_requested")
        request.app.state.experiment["status"] = status


@config_routers.websocket("/ws/stimulus")
async def ws_stimulus(ws: WebSocket):
    await ws.accept()
    clients = ws.app.state.__dict__.setdefault("ws_clients", set())
    clients.add(ws)
    try:
        while True:
            response = await ws.receive_json()
            ws.app.state.experiment["trigger"] = response.get("trigger", False)
    except WebSocketDisconnect:
        pass
    finally:
        clients.discard(ws)
