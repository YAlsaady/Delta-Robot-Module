"""Environment-based configuration for the Delta Robot OPC UA server."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parents[3]


def _string(name: str, default: str) -> str:
    return os.getenv(name, default)


def _integer(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))


def _number(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


def _boolean(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    value = raw_value.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be one of true/false, yes/no, on/off, or 1/0")


@dataclass(frozen=True)
class ServerConfig:
    robot_host: str
    robot_port: int
    robot_unit_id: int
    robot_timeout: float

    endeffector_enabled: bool
    endeffector_port: str
    endeffector_baudrate: int
    endeffector_timeout: float
    endeffector_movement_time: float

    opcua_endpoint: str
    opcua_server_name: str
    opcua_namespace: str

    update_interval_s: float
    program_dir: Path

    @classmethod
    def from_environment(cls) -> "ServerConfig":
        return cls(
            robot_host=_string("DELTA_ROBOT_HOST", "192.168.3.11"),
            robot_port=_integer("DELTA_ROBOT_PORT", 502),
            robot_unit_id=_integer("DELTA_ROBOT_UNIT_ID", 1),
            robot_timeout=_number("DELTA_ROBOT_TIMEOUT_S", 5.0),
            endeffector_enabled=_boolean("DELTA_EE_ENABLED", True),
            endeffector_port=_string("DELTA_EE_PORT", "/dev/ttyUSB0"),
            endeffector_baudrate=_integer("DELTA_EE_BAUDRATE", 115200),
            endeffector_timeout=_number("DELTA_EE_TIMEOUT_S", 1.0),
            endeffector_movement_time=_number("DELTA_EE_MOVEMENT_TIME_S", 1.0),
            opcua_endpoint=_string(
                "DELTA_OPCUA_ENDPOINT", "opc.tcp://0.0.0.0:4840/delta-robot/"
            ),
            opcua_server_name=_string(
                "DELTA_OPCUA_SERVER_NAME", "Delta Robot OPC UA Server"
            ),
            opcua_namespace=_string("DELTA_OPCUA_NAMESPACE", "delta-robot-module"),
            update_interval_s=_number("DELTA_UPDATE_INTERVAL_S", 0.5),
            program_dir=Path(
                _string("DELTA_PROGRAM_DIR", str(MODULE_ROOT / "programs"))
            ).expanduser(),
        )


CONFIG = ServerConfig.from_environment()
