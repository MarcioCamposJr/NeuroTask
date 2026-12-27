import asyncio
import threading
from collections import deque

import socketio

from models.navigation import NavigationConnectionConfig, NavigationStatus


class InVesaliusNavigation:
    def __init__(self, history_size=10, remote_host=""):
        self.__remote_host = remote_host
        self.__connected = False
        self.__sio = socketio.Client()
        self.__coil_at_target_history = deque(
            maxlen=history_size
        )  # Stores last N states
        self.__lock = threading.Lock()

        self.__sio.on("connect", self.__on_connect)
        self.__sio.on("disconnect", self.__on_disconnect)
        self.__sio.on("to_robot", self.__on_message_receive)

    def __on_connect(self):
        with self.__lock:
            self.__coil_at_target_history.clear()
            self.__connected = True

    def __on_disconnect(self):
        print("Disconnected")
        self.__connected = False

    def __on_message_receive(self, msg):
        if msg.get("topic") == "Coil at target":
            state = msg.get("data", {}).get("state")
            if state is not None:
                with self.__lock:
                    self.__coil_at_target_history.append(state)

    async def connect(self, config: NavigationConnectionConfig) -> bool:
        remote_host = f"http://{config.address}:{config.port}"
        if self.__connected and remote_host == self.__remote_host:
            return True
        self.disconnect()
        self.__remote_host = remote_host
        try:
            self.__sio.connect(self.__remote_host, wait_timeout=1)
            # Wait for connection to be established
            while not self.__connected:
                print("Connecting to navigation system...")
                await asyncio.sleep(1.0)
            print("Navigation system connected.")

        except socketio.exceptions.ConnectionError as e:
            print(f"Connection to navigation system failed: {e}")
            self.__connected = False
        except Exception as e:
            print(f"An unexpected error occurred during connection: {e}")
            self.__connected = False
        return self.__connected

    def is_on_target(self) -> bool | None:
        with self.__lock:
            if not self.__connected or not self.__coil_at_target_history:
                return None
            return all(self.__coil_at_target_history)

    def is_connected(self) -> bool:
        return self.__connected

    def status(self) -> NavigationStatus:
        if not self.__connected:
            return NavigationStatus(is_connected=False, is_on_target=False)
        address, port = self.__remote_host.removeprefix("http://").rsplit(":", 1)
        return NavigationStatus(
            is_connected=True,
            is_on_target=self.is_on_target() is True,
            address=address,
            port=int(port),
        )

    def disconnect(self) -> None:
        if self.__connected:
            self.__sio.disconnect()
            print("Disconnected from navigation system.")
