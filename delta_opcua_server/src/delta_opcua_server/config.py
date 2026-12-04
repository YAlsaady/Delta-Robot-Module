from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ServerConfig:
    robot_host: str = "192.168.3.11"
    robot_port: int = 502
    robot_unit_id: int = 1
    robot_timeout: float = 5.0

    endeffector_enabled: bool = True
    endeffector_port: str = "/dev/ttyUSB0"
    endeffector_baudrate: int = 115200
    endeffector_timeout: float = 1.0
    endeffector_movement_time: float = 1.0

    opcua_endpoint: str = "opc.tcp://0.0.0.0:4840/delta-robot/"
    opcua_server_name: str = "Delta Robot OPC UA Server"
    opcua_namespace: str = "delta-robot-module"

    update_interval_s: float = 0.5


CONFIG = ServerConfig()
