"""
High-level Python interface for controlling an endeffector over serial.

The endeffector is controlled by an ESP32 connected via serial at 115200 baud.
Each command is one ASCII line:

    "<opening> <orientation> <reserved> <vacuum>\\n"

where:
    opening     = mapped servo opening value (gripper only)
    orientation = mapped servo orientation value
    reserved    = always 0
    vacuum      = vacuum command (0 = off, 1 = on, 2 = drop)
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from threading import Lock

import serial

VACUUM_OFF = 0
VACUUM_ON = 1
VACUUM_DROP = 2
VACUUM_COMMANDS = (VACUUM_OFF, VACUUM_ON, VACUUM_DROP)


class EndeffectorError(Exception):
    """Base error for endeffector control errors."""


class EndeffectorConnectionError(EndeffectorError):
    """Raised when the serial connection cannot be opened."""


class EndeffectorValueError(EndeffectorError):
    """Raised when an invalid control value is used."""


@dataclass(frozen=True)
class EndeffectorState:
    """Current endeffector state."""

    opening: int
    orientation: int
    vacuum: int
    connected: bool
    moving: bool


class EndeffectorControl:
    """
    High-level API for controlling the endeffector through serial communication.

    The endeffector can control:
    - suction cup vacuum (off, on, drop)
    - orientation of the tool
    - gripper opening, when a gripper is mounted instead of the suction cup
    """

    def __init__(
        self,
        port: str = "/dev/ttyUSB0",
        baudrate: int = 115200,
        timeout: float = 1.0,
        movement_time: float = 1.0,
    ) -> None:
        self._port = port
        self._baudrate = baudrate
        self._timeout = timeout
        self._movement_time = movement_time

        self._serial: serial.Serial | None = None
        self._lock = Lock()

        self._opening = 100
        self._orientation = 90
        self._vacuum = 0

        self._open_min = 90
        self._open_max = 180
        self._orient_min = 30
        self._orient_max = 150

        self._last_control_time = 0.0

    # ------------------------------------------------------------------
    # Connection handling
    # ------------------------------------------------------------------

    def connect(self) -> None:
        """Open the serial connection."""
        with self._lock:
            if self._serial is not None and self._serial.is_open:
                return

            try:
                self._serial = serial.Serial(
                    port=self._port,
                    baudrate=self._baudrate,
                    timeout=self._timeout,
                )
            except serial.SerialException as exc:
                raise EndeffectorConnectionError(
                    f"Could not open serial port {self._port}"
                ) from exc

    def disconnect(self) -> None:
        """Close the serial connection."""
        with self._lock:
            if self._serial is not None:
                self._serial.close()

    @property
    def is_connected(self) -> bool:
        """Return True if the serial connection is open."""
        return self._serial is not None and self._serial.is_open

    def __enter__(self) -> EndeffectorControl:
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.disconnect()

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def is_moving(self) -> bool:
        """
        Return True if the endeffector is assumed to still be moving.

        This is time-based because the ESP32 protocol does not currently
        report a real movement state.
        """
        return (time.time() - self._last_control_time) < self._movement_time

    def get_state(self) -> EndeffectorState:
        """Return the current stored endeffector state."""
        return EndeffectorState(
            opening=self._opening,
            orientation=self._orientation,
            vacuum=self._vacuum,
            connected=self.is_connected,
            moving=self.is_moving(),
        )

    def get_opening(self) -> int:
        """Return current opening value in percent."""
        return self._opening

    def get_orientation(self) -> int:
        """Return current orientation value in degrees."""
        return self._orientation

    def get_vacuum(self) -> int:
        """Return current vacuum command value."""
        return self._vacuum

    # ------------------------------------------------------------------
    # Control
    # ------------------------------------------------------------------

    def control(
        self,
        opening: int,
        orientation: int = -1,
        vacuum: int = 0,
    ) -> bool:
        """
        Control the endeffector.

        Args:
            opening:
                Gripper opening in percent, range 0..100.
            orientation:
                Gripper orientation in degrees, range 0..180.
                Use -1 to keep the current orientation.
            vacuum:
                Vacuum command:
                    0 = off
                    1 = on
                    2 = drop

        Returns:
            True if the command was sent.
            False if the serial connection is not open.
        """
        if not self.is_connected:
            return False

        if not 0 <= opening <= 100:
            raise EndeffectorValueError("Opening must be between 0 and 100 percent")

        if orientation == -1:
            orientation = self._orientation

        if not 0 <= orientation <= 180:
            raise EndeffectorValueError("Orientation must be between 0 and 180 degrees")

        vacuum = int(vacuum)

        if vacuum not in VACUUM_COMMANDS:
            raise EndeffectorValueError("Vacuum must be 0 (off), 1 (on) or 2 (drop)")

        if (
            self._opening == opening
            and self._orientation == orientation
            and self._vacuum == vacuum
        ):
            return True

        now = time.time()

        if self._opening != opening or self._orientation != orientation:
            self._last_control_time = now
        else:
            self._last_control_time = now + self._movement_time

        self._opening = opening
        self._orientation = orientation
        self._vacuum = vacuum

        servo_opening = self._map_opening_to_servo(opening)
        servo_orientation = self._map_orientation_to_servo(orientation)

        command = f"{servo_opening} {servo_orientation} 0 {vacuum}\n"

        with self._lock:
            if self._serial is None or not self._serial.is_open:
                return False

            self._serial.write(command.encode("ascii"))

        return True

    def open(self) -> bool:
        """Open the gripper fully."""
        return self.control(opening=0)

    def close(self) -> bool:
        """Close the gripper fully."""
        return self.control(opening=100)

    def rotate(self, orientation: int) -> bool:
        """
        Rotate the endeffector to a specific orientation.

        Args:
            orientation: Orientation in degrees, range 0..180.
        """
        return self.control(
            opening=self._opening,
            orientation=orientation,
            vacuum=self._vacuum,
        )

    def set_vacuum(self, vacuum: int) -> bool:
        """
        Set the vacuum command.

        Args:
            vacuum:
                0 = off
                1 = on
                2 = drop
        """
        return self.control(
            opening=self._opening,
            orientation=self._orientation,
            vacuum=vacuum,
        )

    # ------------------------------------------------------------------
    # Conversion helpers
    # ------------------------------------------------------------------

    def _map_opening_to_servo(self, opening: int) -> int:
        """Map opening in percent to servo value."""
        return int((opening * (self._open_max - self._open_min) / 100) + self._open_min)

    def _map_orientation_to_servo(self, orientation: int) -> int:
        """Map orientation in degrees to servo value."""
        return 180 - int(
            (orientation * (self._orient_max - self._orient_min) / 180)
            + self._orient_min
        )
