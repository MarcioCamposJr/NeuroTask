from typing import Protocol

from models.navigation import NavigationConnectionConfig, NavigationStatus


class NavigationSystem(Protocol):
    async def connect(self, config: NavigationConnectionConfig) -> bool: ...

    def disconnect(self) -> None: ...

    def status(self) -> NavigationStatus: ...

    def is_connected(self) -> bool: ...

    def is_on_target(self) -> bool | None:
        """Return None when no target observation is available."""
        ...
