import magicpy as mp
from serial import serialutil


class MagVentureTMS:
    def __init__(self):
        self._device = None
        self.is_connected = False
        self.port = ""
        self.port_name = ""

    def available_ports(self) -> list:
        return mp.list_serial_ports()

    async def connect(self, port: str, port_name: str) -> bool:
        try:
            self._device = mp.MagVenture(port)
            self._device.connect()
            self.port_name = port_name
            self.port = port
            await self._check_connection()
            if not self.is_connected:
                self._device = None
                self.port = ""
                self.port_name = ""

        except (serialutil.SerialException, serialutil.PortNotOpenError) as e:
            print(f"Failed to open port {port}: {e}")
            self._device = None
            self.is_connected = False
            raise
        return self.is_connected

    async def _check_connection(self):
        if self._device is None:
            self.is_connected = False
            return
        if not self._device.port.is_open:
            print("Device port closed during connection.")
            self.is_connected = False
            return
        try:
            status = self._device.get_status()
            if status and status[0] != "Empty":
                self.is_connected = True
            else:
                self.is_connected = False
        except serialutil.PortNotOpenError:
            self.is_connected = False
        except Exception:
            self.is_connected = False

    async def enable(self, enable: bool) -> None:
        if self.is_connected:
            if enable:
                self._device.arm()
            else:
                self._device.disarm()

    async def set_intensity(self, intensity: int) -> None:
        if self.is_connected:
            self._device.set_amplitude(intensity)

    async def single_pulse(self) -> None:
        if self.is_connected:
            self._device.fire()
