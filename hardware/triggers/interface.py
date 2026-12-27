from typing import Protocol

from models.trigger_models import TriggerConnection


class TriggerDevice(Protocol):
    """Marker output and connection controls used by the current operator UI."""

    def available_ports(self) -> list[str]: ...

    def connect(self, port: str, baudrate: int) -> bool: ...

    async def status(self) -> TriggerConnection: ...

    def pulse_default_trigger(self, code: int | None = None) -> None: ...

    def pulse_tms_trigger(self, code: int | None = None) -> None:
        """Mark a TMS event on the EEG recording."""
        ...
