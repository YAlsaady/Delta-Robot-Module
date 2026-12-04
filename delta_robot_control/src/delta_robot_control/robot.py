"""
High-level Python interface for controlling an igus Delta Robot over Modbus TCP.

This module provides only robot-level functions. It does not access pyModbusTCP
functions directly. All low-level communication is handled by modbus.py.
"""

from __future__ import annotations

import json
import time
import math
from dataclasses import dataclass
from pathlib import Path
from threading import Event, Lock, Thread

from .modbus import RobotModbusClient
from .registers import Coil, HoldingRegister, InputRegister, digital_input_coil

from delta_endeffector_control import EndeffectorControl


@dataclass(frozen=True)
class CartesianPosition:
    """Cartesian robot position in millimetres."""
    x: float
    y: float
    z: float


class DeltaRobotControl:
    """High-level API for basic igus Delta Robot control."""

    def __init__(
        self,
        host: str,
        port: int = 502,
        unit_id: int = 1,
        timeout: float = 3.0,
        auto_open: bool = True,
        auto_close: bool = False,
        endeffector: EndeffectorControl | None = None,
    ) -> None:
        self._modbus = RobotModbusClient(
            host=host,
            port=port,
            unit_id=unit_id,
            timeout=timeout,
            auto_open=auto_open,
            auto_close=auto_close,
            retries=2,
            retry_delay_s=0.05,
        )

        self._endeffector = endeffector

        self._state_lock = Lock()
        self._busy = False
        self._program_running = False
        self._stop_event = Event()
        self._program_thread: Thread | None = None

        self._current_program_name: str | None = None
        self._current_program_step = 0
        self._program_step_count = 0
        self._program_progress = 0.0

        self._has_error = False
        self._last_error = ""

        self.reset()
        self.set_zero_torque(False)
        self.enable()

        self.reference_all()
        timeout = time.time() + 20
        while not self.is_referenced():
            if time.time() > timeout:
                self._set_error("Referencing timeout")
                return
            time.sleep(1)

        time.sleep(1)
        self.reset()

    # ------------------------------------------------------------------
    # Connection handling
    # ------------------------------------------------------------------

    def connect(self) -> None:
        """Open the Modbus TCP connection."""
        self._modbus.connect()

    def disconnect(self) -> None:
        """Close the Modbus TCP connection."""
        self.disconnect_endeffector()
        self._modbus.disconnect()

    @property
    def is_connected(self) -> bool:
        """Return True if the Modbus TCP socket is open."""
        return self._modbus.is_open

    def __enter__(self) -> DeltaRobotControl:
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.disconnect()

    # ------------------------------------------------------------------
    # Error handling
    # ------------------------------------------------------------------

    def _set_error(self, message: str) -> None:
        """Set internal error state."""
        with self._state_lock:
            self._has_error = True
            self._last_error = str(message)

    def _clear_error(self) -> None:
        """Clear internal error state."""
        with self._state_lock:
            self._has_error = False
            self._last_error = ""

    def has_error(self) -> bool:
        """Return True if an internal error is active."""
        with self._state_lock:
            return self._has_error

    def get_last_error(self) -> str:
        """Return the last internal error message."""
        with self._state_lock:
            return self._last_error

    # ------------------------------------------------------------------
    # Endeffector
    # ------------------------------------------------------------------

    def has_endeffector(self) -> bool:
        """Return True if an endeffector instance is assigned."""
        return self._endeffector is not None

    def connect_endeffector(self) -> bool:
        """Connect the assigned endeffector."""
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        self._endeffector.connect()
        return self._endeffector.is_connected

    def disconnect_endeffector(self) -> None:
        """Disconnect the assigned endeffector."""
        if self._endeffector is not None:
            self._endeffector.disconnect()

    def is_endeffector_connected(self) -> bool:
        """Return True if the assigned endeffector is connected."""
        return self._endeffector is not None and self._endeffector.is_connected

    def is_endeffector_moving(self) -> bool:
        """Return True if the endeffector is assumed to be moving."""
        if self._endeffector is None:
            return False

        return self._endeffector.is_moving()

    def control_endeffector(
        self,
        opening: int,
        orientation: int = -1,
        vacuum: int = 0,
    ) -> bool:
        """
        Control the assigned endeffector.

        Args:
            opening: Gripper opening in percent.
            orientation: Orientation in degrees. Use -1 to keep current orientation.
            vacuum: Vacuum command (0 = off, 1 = on, 2 = drop).

        Returns:
            True if the command was sent.
            False if no endeffector is assigned or connected.
        """
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        if not self._endeffector.is_connected:
            self._set_error("Endeffector is not connected")
            return False

        success = self._endeffector.control(
            opening=opening,
            orientation=orientation,
            vacuum=vacuum,
        )

        if not success:
            self._set_error("Endeffector control command failed")

        return success

    def open_endeffector(self) -> bool:
        """Open the endeffector gripper."""
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        success = self._endeffector.open()

        if not success:
            self._set_error("Open endeffector command failed")

        return success

    def close_endeffector(self) -> bool:
        """Close the endeffector gripper."""
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        success = self._endeffector.close()

        if not success:
            self._set_error("Close endeffector command failed")

        return success

    def rotate_endeffector(self, orientation: int) -> bool:
        """Rotate the endeffector."""
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        success = self._endeffector.rotate(orientation)

        if not success:
            self._set_error("Rotate endeffector command failed")

        return success

    def set_vacuum(self, vacuum: int) -> bool:
        """Set the vacuum command (0 = off, 1 = on, 2 = drop)."""
        if self._endeffector is None:
            self._set_error("No endeffector is assigned")
            return False

        success = self._endeffector.set_vacuum(vacuum)

        if not success:
            self._set_error("Set vacuum command failed")

        return success

    def get_endeffector_opening(self) -> int:
        if self._endeffector is None:
            return 0

        return self._endeffector.get_opening()

    def get_endeffector_orientation(self) -> int:
        if self._endeffector is None:
            return 0

        return self._endeffector.get_orientation()

    def get_endeffector_vacuum(self) -> int:
        if self._endeffector is None:
            return 0

        return self._endeffector.get_vacuum()

    # ------------------------------------------------------------------
    # Control
    # ------------------------------------------------------------------

    def enable(self) -> None:
        """Enable the robot if it is not already enabled."""
        if not self.is_enabled():
            self._modbus.pulse_coil(Coil.ENABLE_DISABLE)

    def disable(self) -> None:
        """Disable the robot if it is currently enabled."""
        if self.is_enabled():
            self._modbus.pulse_coil(Coil.ENABLE_DISABLE)

    def reference_all(self) -> None:
        """Start referencing all robot joints."""
        self.enable()
        self._modbus.pulse_coil(Coil.REFERENCE_ALL)

    def reset(self) -> None:
        """
        Reset the robot controller and clear the internal error state.

        For OPC UA:
            Reset()
            -> controller reset
            -> HasError = False
            -> LastError = ""
        """
        self._modbus.pulse_coil(Coil.RESET)
        self.enable()
        self._clear_error()
        self.set_vacuum(0)

    def set_zero_torque(self, enable: bool = True) -> None:
        """
        Enable or disable zero torque mode.

        Zero torque mode allows manual movement of the robot by hand.
        """
        if enable and not self.is_zero_torque():
            self._modbus.write_coil(Coil.ZERO_TORQUE_MODE_ENABLE, True)

        elif not enable and self.is_zero_torque():
            self._modbus.write_coil(Coil.ZERO_TORQUE_MODE_ENABLE, False)
            self.reset()

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def is_enabled(self) -> bool:
        """Return True if the robot is enabled."""
        return self._modbus.read_coil(Coil.ENABLE_DISABLE)

    def is_operating_okay(self) -> bool:
        """Return True if the robot controller is operating normally."""
        return self._modbus.read_coil(Coil.IS_OPERATING_OKAY)

    def is_referenced(self) -> bool:
        """Return True if all robot joints are referenced."""
        return self._modbus.read_coil(Coil.REFERENCE_ALL)

    def is_busy(self) -> bool:
        """Return True if the robot is reserved by a running command or program."""
        with self._state_lock:
            return self._busy

    def is_program_running(self) -> bool:
        """Return True if a robot program is currently running."""
        with self._state_lock:
            return self._program_running

    def is_stop_requested(self) -> bool:
        """Return True if a program stop was requested."""
        return self._stop_event.is_set()

    def is_moving(self) -> bool:
        """Return True if the robot is currently moving."""
        return self._modbus.read_coil(Coil.IS_MOVING)

    def is_zero_torque(self) -> bool:
        """Return True if zero torque mode is currently enabled."""
        return self._modbus.read_coil(Coil.ZERO_TORQUE_MODE_ENABLE)

    # ------------------------------------------------------------------
    # Getter
    # ------------------------------------------------------------------

    def get_cartesian_position(self) -> CartesianPosition:
        """
        Read the current cartesian position in millimetres.

        Returns:
            CartesianPosition with x, y and z in mm.
        """
        x_raw, y_raw, z_raw = self._modbus.read_int32_array_input(
            InputRegister.CURRENT_POSITION_CARTESIAN,
            count=3,
        )

        return CartesianPosition(
            x=x_raw * 0.01,
            y=y_raw * 0.01,
            z=z_raw * 0.01,
        )

    def get_velocity(self) -> float:
        """Read the MoveTo velocity."""
        raw_value = self._modbus.read_int16_holding(
            HoldingRegister.VELOCITY_FOR_MOVETO
        )

        return raw_value * 0.1

    def get_override_velocity(self) -> float:
        """Read the global override velocity in percent."""
        raw_value = self._modbus.read_uint16_holding(HoldingRegister.OVERRIDE)

        return raw_value * 0.01

    def get_current_program_name(self) -> str:
        """Return the current program name."""
        with self._state_lock:
            return self._current_program_name or ""

    def get_current_program_step(self) -> int:
        """Return the currently executed program step."""
        with self._state_lock:
            return self._current_program_step

    def get_program_step_count(self) -> int:
        """Return the number of steps in the current program."""
        with self._state_lock:
            return self._program_step_count

    def get_program_progress(self) -> float:
        """Return the current program progress in percent."""
        with self._state_lock:
            return self._program_progress

    # ------------------------------------------------------------------
    # Internal movement helpers
    # ------------------------------------------------------------------

    def _move_cartesian_unchecked(
        self,
        x: float,
        y: float,
        z: float,
        relative: bool = False,
        velocity: float | None = None,
    ) -> None:
        """
        Move cartesian without checking busy state.

        This method is used internally by program execution.
        """
        if velocity is not None:
            self.set_velocity(velocity)

        self._modbus.write_int32_array_holding(
            HoldingRegister.TARGET_POSITION_CARTESIAN,
            [
                round(x * 100),
                round(y * 100),
                round(z * 100),
            ],
        )

        if relative:
            self._modbus.pulse_coil(Coil.START_MOVETO_CART_RELATIVE_BASE)
        else:
            self._modbus.pulse_coil(Coil.START_MOVETO_CART)

    def _move_axial_unchecked(
        self,
        a1: float,
        a2: float,
        a3: float,
        relative: bool = False,
        velocity: float | None = None,
    ) -> None:
        """
        Move axes without checking busy state.

        This method is used internally by program execution.
        """
        if velocity is not None:
            self.set_velocity(velocity)

        self._modbus.write_int32_array_holding(
            HoldingRegister.TARGET_POSITION_ROBOT_JOINTS,
            [
                round(a1 * 100),
                round(a2 * 100),
                round(a3 * 100),
            ],
        )

        if relative:
            self._modbus.pulse_coil(Coil.START_MOVETO_JOINT_RELATIVE)
        else:
            self._modbus.pulse_coil(Coil.START_MOVETO_JOINT)

    def _wait_until_motion_finished(
        self,
        poll_interval_s: float = 0.05,
        start_delay_s: float = 0.1,
    ) -> bool:
        """
        Wait until the current robot motion is finished.

        Returns:
            True if the motion finished normally.
            False if a stop was requested.
        """
        time.sleep(start_delay_s)

        while self.is_moving():
            if self._stop_event.is_set():
                self.stop_motion()
                return False

            time.sleep(poll_interval_s)

        return True

    def _move_during_condition_unchecked(
        self,
        x: float,
        y: float,
        z: float,
        velocity: float,
        input_index: int = 1,
        poll_interval_s: float = 0.05,
        timeout_s: float = 10.0,
    ) -> bool:
        """
        Move to a cartesian target while a digital input condition is active.

        This is useful during transport:
        if the transported object is lost, the motion is stopped.
        When the condition becomes active again, the motion is continued.

        Returns:
            True if the target was reached.
            False if the motion was stopped.
        """
        while not self._stop_event.is_set():
            self._move_cartesian_unchecked(
                x=x,
                y=y,
                z=z,
                velocity=velocity,
            )

            time.sleep(0.1)
            interrupted = False

            start_time = time.time()
            while self.is_moving():
                if self._stop_event.is_set():
                    self.stop_motion()
                    return False
                if time.time() - start_time > timeout_s:
                    self.stop_motion()
                    self._set_error(
                        f"Card not found within {timeout_s:.1f} seconds"
                    )
                    return False

                if not self.get_digital_input(input_index):
                    self.stop_motion()
                    interrupted = True

                    while not self.get_digital_input(input_index):
                        if self._stop_event.is_set():
                            self.stop_motion()
                            return False

                        time.sleep(poll_interval_s)

                    break

                time.sleep(poll_interval_s)

            if interrupted:
                continue

            if not self.is_moving():
                return True

        self.stop_motion()
        return False

    def _move_after_condition_unchecked(
        self,
        x: float,
        y: float,
        z: float,
        velocity: float,
        input_index: int = 1,
        poll_interval_s: float = 0.05,
    ) -> bool:
        """
        Move to a cartesian target after a digital input condition is no longer active.

        This is useful after dropping an object:
        the robot waits until the object is released, then continues.

        Returns:
            True if the target was reached.
            False if the motion was stopped.
        """
        while self.get_digital_input(input_index):
            if self._stop_event.is_set():
                self.stop_motion()
                return False

            time.sleep(poll_interval_s)

        self._move_cartesian_unchecked(
            x=x,
            y=y,
            z=z,
            velocity=velocity,
        )

        return self._wait_until_motion_finished(
            poll_interval_s=poll_interval_s,
        )

    # ------------------------------------------------------------------
    # Movement
    # ------------------------------------------------------------------

    def set_velocity(self, velocity: float) -> None:
        """
        Set the velocity used for MoveTo motions.

        For cartesian motions, the value is interpreted as mm/s.
        For joint motions, the value is interpreted as percent.
        The actual motion speed also depends on the global override velocity.
        """
        if velocity < 0:
            raise ValueError("Velocity must not be negative")

        raw_value = round(velocity * 10)
        self._modbus.write_int16_holding(
            HoldingRegister.VELOCITY_FOR_MOVETO,
            raw_value,
        )

    def set_override_velocity(self, override_percent: float) -> None:
        """Set the global override velocity in percent."""
        if not 0 <= override_percent <= 100:
            raise ValueError("Override velocity must be between 0 and 100 percent")

        raw_value = round(override_percent * 100)
        self._modbus.write_uint16_holding(
            HoldingRegister.OVERRIDE,
            raw_value,
        )

    def stop_motion(self) -> None:
        """
        Stop or interrupt the current motion.

        This method sends a relative cartesian MoveTo command with
        offset 0, 0, 0.
        """
        self._modbus.write_int32_array_holding(
            HoldingRegister.TARGET_POSITION_CARTESIAN,
            [0, 0, 0],
        )

        self._modbus.pulse_coil(Coil.START_MOVETO_CART_RELATIVE_BASE)

    def move_cartesian(
        self,
        x: float,
        y: float,
        z: float,
        relative: bool = False,
        velocity: float | None = None,
    ) -> bool:
        """
        Move the robot in cartesian coordinates.

        Returns:
            True if the movement command was accepted.
            False if the robot is busy.
        """
        if self.is_busy():
            self._set_error("Robot is busy")
            return False

        self._move_cartesian_unchecked(
            x=x,
            y=y,
            z=z,
            relative=relative,
            velocity=velocity,
        )

        return True

    def move_axial(
        self,
        a1: float,
        a2: float,
        a3: float,
        relative: bool = False,
        velocity: float | None = None,
    ) -> bool:
        """
        Move the robot axes.

        Returns:
            True if the movement command was accepted.
            False if the robot is busy.
        """
        if self.is_busy():
            self._set_error("Robot is busy")
            return False

        self._move_axial_unchecked(
            a1=a1,
            a2=a2,
            a3=a3,
            relative=relative,
            velocity=velocity,
        )

        return True

    # ------------------------------------------------------------------
    # Program helpers
    # ------------------------------------------------------------------

    def _load_program_resolved(
        self,
        filepath: str | Path,
        call_stack: list[Path] | None = None,
    ) -> list[dict]:
        path = Path(filepath).resolve()

        if call_stack is None:
            call_stack = []

        if path in call_stack:
            raise ValueError(f"Recursive program call detected: {path}")

        call_stack.append(path)

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            program = data["program"]

            if not isinstance(program, list):
                raise ValueError("JSON field 'program' must be a list")

            resolved_program: list[dict] = []

            for step in program:
                if not isinstance(step, dict):
                    raise ValueError("Each program step must be a JSON object")

                function = step.get("function")

                if function == "call":
                    args = step.get("args")

                    if not isinstance(args, str):
                        raise ValueError("Invalid call step: expected filename as string")

                    called_path = path.parent / args
                    called_program = self._load_program_resolved(
                        called_path,
                        call_stack=call_stack,
                    )
                    resolved_program.extend(called_program)

                else:
                    resolved_program.append(step)

            return resolved_program

        finally:
            call_stack.pop()

    def _run_program(self, program: list[dict]) -> None:
        """
        Internal program worker.

        Runs in a background thread.
        """
        completed = False

        try:
            if not self._stop_event.is_set():
                self.reset()
                self.set_zero_torque(False)
                self.enable()

                if not self.is_referenced():
                    self.reference_all()

                    timeout = time.time() + 20

                    while not self.is_referenced():
                        if self._stop_event.is_set():
                            return

                        if time.time() > timeout:
                            self._set_error("Referencing timeout")
                            return

                        time.sleep(1)

                time.sleep(1)
                self.enable()

            for index, step in enumerate(program, start=1):
                if self._stop_event.is_set():
                    break

                with self._state_lock:
                    self._current_program_step = index
                    self._program_progress = round((index / len(program)) * 100, 2)

                success = self._execute_program_step(step)

                if not success:
                    if not self._stop_event.is_set() and not self.has_error():
                        self._set_error(f"Program step {index} failed")

                    return

            completed = not self._stop_event.is_set()

        except Exception as exc:
            self._set_error(str(exc))

        finally:
            with self._state_lock:
                self._busy = False
                self._program_running = False

                if completed:
                    self._program_progress = 100.0

    def _execute_program_step(self, step: dict) -> bool:
        function = step.get("function")
        args = step.get("args", [])

        if not self._execute_endeffector_step(step):
            return False

        if function == "lin":
            return self._execute_lin_step(args)

        if function == "srch":
            return self._execute_search_step(args)

        self._set_error(f"Unsupported program function: {function}")
        return False

    def _execute_lin_step(self, args) -> bool:
        if not isinstance(args, list) or len(args) < 2:
            self._set_error("Invalid lin step: expected position and velocity")
            return False

        position = args[0]
        velocity = args[1]
        condition = args[2] if len(args) >= 3 else None

        if not isinstance(position, list) or len(position) != 3:
            self._set_error("Invalid lin position: expected [x, y, z]")
            return False

        x, y, z = position

        if condition == "transport":
            return self._move_during_condition_unchecked(
                x=x,
                y=y,
                z=z,
                velocity=velocity,
            )

        if condition == "drop":
            return self._move_after_condition_unchecked(
                x=x,
                y=y,
                z=z,
                velocity=velocity,
            )

        if condition is not None:
            self._set_error(f"Unsupported lin condition: {condition}")
            return False

        self._move_cartesian_unchecked(
            x=x,
            y=y,
            z=z,
            velocity=velocity,
        )

        return self._wait_until_motion_finished()

    def _execute_endeffector_step(self, step: dict) -> bool:
        """
        Execute optional endeffector command from a program step.

        Supported:
            "endeffector": "suction"
            "endeff_args": [vacuum, orientation]

            "endeffector": "gripper"
            "endeff_args": [opening, orientation]
        """
        endeffector_type = step.get("endeffector", "")
        endeffector_args = step.get("endeff_args", [])

        if not endeffector_type:
            return True

        if self._endeffector is None:
            self._set_error(
                "Program requires endeffector, but no endeffector is assigned"
            )
            return False

        if not self._endeffector.is_connected:
            self._set_error(
                "Program requires endeffector, but endeffector is not connected"
            )
            return False

        if endeffector_type == "suction":
            if not isinstance(endeffector_args, list) or len(endeffector_args) < 1:
                self._set_error("Invalid suction endeffector args")
                return False

            vacuum = int(endeffector_args[0])
            orientation = int(endeffector_args[1]) if len(endeffector_args) >= 2 else -1

            success = self._endeffector.control(
                opening=100,
                orientation=orientation,
                vacuum=vacuum,
            )

            if not success:
                self._set_error("Suction endeffector command failed")

            return success

        if endeffector_type == "gripper":
            if not isinstance(endeffector_args, list) or len(endeffector_args) < 1:
                self._set_error("Invalid gripper endeffector args")
                return False

            opening = int(endeffector_args[0])
            orientation = int(endeffector_args[1]) if len(endeffector_args) >= 2 else -1

            success = self._endeffector.control(
                opening=opening,
                orientation=orientation,
            )

            if not success:
                self._set_error("Gripper endeffector command failed")

            return success

        self._set_error(f"Unsupported endeffector type: {endeffector_type}")
        return False

    # ------------------------------------------------------------------
    # Programs
    # ------------------------------------------------------------------

    def stop_program(self) -> None:
        """
        Request stopping the currently running program.

        This method is always allowed, even if the robot is busy.
        """
        self._stop_event.set()
        self.stop_motion()

    def run_program_file(self, filepath: str | Path) -> bool:
        path = Path(filepath)

        try:
            program = self._load_program_resolved(path)

        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            self._set_error(f"Could not load program file: {exc}")
            return False

        if not program:
            self._set_error("Program is empty")
            return False

        with self._state_lock:
            if self._busy:
                self._has_error = True
                self._last_error = "Robot is busy"
                return False

            self._busy = True
            self._program_running = True
            self._stop_event.clear()
            self._current_program_name = path.name
            self._current_program_step = 0
            self._program_step_count = len(program)
            self._program_progress = 0.0
            self._has_error = False
            self._last_error = ""

        self._program_thread = Thread(
            target=self._run_program,
            args=(program,),
            daemon=True,
        )
        self._program_thread.start()

        return True

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    @staticmethod
    def _vector_length(vector: list[float]) -> float:
        """Return the Euclidean length of a 3D vector."""
        return math.sqrt(
            vector[0] ** 2
            + vector[1] ** 2
            + vector[2] ** 2
        )

    @classmethod
    def _normalize_vector(cls, vector: list[float]) -> list[float]:
        """Return the normalized direction of a 3D vector."""
        length = cls._vector_length(vector)

        if length == 0:
            raise ValueError("Cannot normalize zero-length vector")

        return [
            vector[0] / length,
            vector[1] / length,
            vector[2] / length,
        ]

    def _execute_search_step(self, args) -> bool:
        """
        Execute a search step from the JSON program.

        Expected:
            "args": [[x1, y1, z1], [x2, y2, z2]]

        Optional:
            "args": [[x1, y1, z1], [x2, y2, z2], distance]
        """
        if not isinstance(args, list) or len(args) < 2:
            self._set_error("Invalid srch step: expected start and end position")
            return False

        start = args[0]
        end = args[1]
        distance = args[2] if len(args) >= 3 else 0.0

        if not isinstance(start, list) or len(start) != 3:
            self._set_error("Invalid srch start position: expected [x, y, z]")
            return False

        if not isinstance(end, list) or len(end) != 3:
            self._set_error("Invalid srch end position: expected [x, y, z]")
            return False

        return self._search_unchecked(
            start=start,
            end=end,
            distance=distance,
        )

    def _search_unchecked(
        self,
        start: list[float],
        end: list[float],
        distance: float = 0.0,
        input_index: int = 1,
        search_velocity: float = 15.0,
        approach_velocity: float = 10.0,
        return_velocity: float = 100.0,
        poll_interval_s: float = 0.05,
        search_timeout_s: float = 10.0,
    ) -> bool:
        """
        Internal search routine without busy check.

        Used by program execution.

        If the card/object is not detected within search_timeout_s seconds,
        the motion is stopped, an error is stored, and False is returned.
        """
        if len(start) != 3:
            raise ValueError("start must contain exactly three values: [x, y, z]")

        if len(end) != 3:
            raise ValueError("end must contain exactly three values: [x, y, z]")

        x1, y1, z1 = start
        x2, y2, z2 = end

        path = [
            x2 - x1,
            y2 - y1,
            z2 - z1,
        ]

        max_path_length = self._vector_length(path)

        if max_path_length == 0:
            self._set_error("Search start and end position are identical")
            return False

        direction = self._normalize_vector(path)

        # Move to search start position.
        self._move_cartesian_unchecked(
            x=x1,
            y=y1,
            z=z1,
        )

        if not self._wait_until_motion_finished(
            poll_interval_s=poll_interval_s,
        ):
            return False

        if self._stop_event.is_set():
            return False

        # Move from start to end while checking the input.
        self._move_cartesian_unchecked(
            x=x2,
            y=y2,
            z=z2,
            velocity=search_velocity,
        )

        found = False
        found_position = None

        search_start_time = time.time()

        time.sleep(0.1)

        while self.is_moving():
            if self._stop_event.is_set():
                self.stop_motion()
                return False

            if self.get_digital_input(input_index):
                self.stop_motion()
                found = True
                found_position = self.get_cartesian_position()
                break

            if time.time() - search_start_time > search_timeout_s:
                self.stop_motion()
                self._set_error(
                    f"Card not found during search within {search_timeout_s:.1f} seconds"
                )
                return False

            time.sleep(poll_interval_s)

        if not found or found_position is None:
            self._set_error("Card not found during search")
            return False

        new_position = [
            found_position.x + distance * direction[0],
            found_position.y + distance * direction[1],
            found_position.z + distance * direction[2],
        ]

        new_path = [
            new_position[0] - x1,
            new_position[1] - y1,
            new_position[2] - z1,
        ]

        new_length = self._vector_length(new_path)

        if new_length < max_path_length:
            target = new_position
        else:
            target = end

        # Move slowly to final detected/limited position.
        self._move_cartesian_unchecked(
            x=target[0],
            y=target[1],
            z=target[2],
            velocity=approach_velocity,
        )

        if not self._wait_until_motion_finished(
            poll_interval_s=poll_interval_s,
        ):
            return False

        if self._stop_event.is_set():
            return False

        # Return to start position.
        self._move_cartesian_unchecked(
            x=x1,
            y=y1,
            z=z1,
            velocity=return_velocity,
        )

        return self._wait_until_motion_finished(
            poll_interval_s=poll_interval_s,
        )

    def search(
        self,
        start: list[float],
        end: list[float],
        distance: float = 0.0,
        input_index: int = 2,
        search_velocity: float = 15.0,
        approach_velocity: float = 10.0,
        return_velocity: float = 100.0,
        poll_interval_s: float = 0.05,
    ) -> bool:
        """
        Search for an object between a start and end position.

        The robot moves from start to end. If the digital input becomes active,
        the motion is stopped. The robot can then move an additional distance
        in the search direction, without exceeding the end point.

        Returns:
            True if the search routine finished.
            False if the robot is busy or the routine was stopped.
        """
        if self.is_busy():
            self._set_error("Robot is busy")
            return False

        return self._search_unchecked(
            start=start,
            end=end,
            distance=distance,
            input_index=input_index,
            search_velocity=search_velocity,
            approach_velocity=approach_velocity,
            return_velocity=return_velocity,
            poll_interval_s=poll_interval_s,
        )

    # ------------------------------------------------------------------
    # Digital I/O
    # ------------------------------------------------------------------

    def get_digital_input(self, index: int) -> bool:
        """
        Read a digital input.

        Args:
            index: Digital input index from 0 to 63.
        """
        return self._modbus.read_coil(digital_input_coil(index))

    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------

    def get_voltage(self) -> float:
        """
        Read controller voltage in volts.

        Scale:
            register value 2400 -> 24.00 V
        """
        raw_value = self._modbus.read_uint16_input(InputRegister.VOLTAGE)

        return raw_value * 0.01

    def get_current_total(self) -> int:
        """Read total current in mA."""
        return self._modbus.read_uint16_input(InputRegister.CURRENT_TOTAL)

    def get_joint_electronics_temperatures(self) -> tuple[float, float, float]:
        """
        Read robot joint electronics temperatures in °C.

        Returns:
            Temperatures of axis 1, axis 2 and axis 3.
        """
        raw_values = self._modbus.read_int16_array_input(
            InputRegister.TEMPERATURE_ROBOT_JOINT_ELECTRONICS,
            count=3,
        )

        return tuple(value * 0.1 for value in raw_values)

    def get_joint_motor_temperatures(self) -> tuple[float, float, float]:
        """
        Read robot joint motor temperatures in °C.

        Note:
            These values are only available for some robots.
        """
        raw_values = self._modbus.read_int16_array_input(
            InputRegister.TEMPERATURE_ROBOT_JOINT_MOTORS,
            count=3,
        )

        return tuple(value * -0.1 for value in raw_values)

    def get_work_load(self) -> float:
        """
        Read controller work load in percent.

        Scale:
            register value 1234 -> 12.34 %
        """
        raw_value = self._modbus.read_uint16_input(InputRegister.WORK_LOAD)

        return raw_value * 0.01

    def get_uptime_motion(self) -> int:
        """Read total motion uptime in minutes."""
        return self._modbus.read_uint32_input(InputRegister.UPTIME_MOTION)

    def print_controller_info(self) -> None:
        """
        Print basic controller and Modbus information.

        This is useful at startup to check which robot controller software
        and Modbus mapping version is currently used.
        """
        software_id = self._modbus.read_uint16_input(InputRegister.SOFTWARE_ID)
        software_major = self._modbus.read_uint16_input(
            InputRegister.SOFTWARE_VERSION_MAJOR
        )
        software_minor = self._modbus.read_uint16_input(
            InputRegister.SOFTWARE_VERSION_MINOR
        )
        mapping_version = self._modbus.read_uint16_input(
            InputRegister.MODBUS_MAPPING_VERSION
        )

        print("Delta Robot Controller")
        print(f"  Software ID:            {software_id}")
        print(f"  Software Version:       {software_major}.{software_minor}")
        print(f"  Modbus Mapping Version: {mapping_version}")

        # if mapping_version < 3:
        #     print("  Warning: Stop MoveTo coil 107 may not be available.")
        # else:
        #     print("  Stop MoveTo coil 107:   likely available")
