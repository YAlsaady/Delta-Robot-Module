from __future__ import annotations

import asyncio
import logging

from asyncua import Server

from delta_robot_control import DeltaRobotControl
from delta_endeffector_control import EndeffectorControl

from .config import CONFIG, ServerConfig
from .methods import register_methods
from .nodes import create_nodes
from .updater import update_loop


logging.basicConfig(
    level=logging.WARNING, # INFO, WARNING, ERROR
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


async def async_main(config: ServerConfig = CONFIG) -> None:
    endeffector = None

    if config.endeffector_enabled:
        endeffector = EndeffectorControl(
            port=config.endeffector_port,
            baudrate=config.endeffector_baudrate,
            timeout=config.endeffector_timeout,
            movement_time=config.endeffector_movement_time,
        )
    robot = DeltaRobotControl(
        host=config.robot_host,
        port=config.robot_port,
        unit_id=config.robot_unit_id,
        timeout=config.robot_timeout,
        endeffector=endeffector,
    )

    robot.connect()
    robot.print_controller_info()

    if config.endeffector_enabled:
        try:
            connected = robot.connect_endeffector()
            if connected:
                print("Endeffector connected")
            else:
                print("Warning: Endeffector not connected")
        except Exception as exc:
            print(f"Warning: Could not connect endeffector: {exc}")

    server = Server()
    await server.init()

    server.set_endpoint(config.opcua_endpoint)
    server.set_server_name(config.opcua_server_name)

    namespace_index = await server.register_namespace(config.opcua_namespace)

    nodes = await create_nodes(server, namespace_index)
    await register_methods(nodes, robot, namespace_index, config.program_dir)

    logger.info("Starting OPC UA server at %s", config.opcua_endpoint)

    try:
        async with server:
            await update_loop(
                nodes=nodes,
                robot=robot,
                update_interval_s=config.update_interval_s,
            )

    finally:
        robot.disconnect()
        logger.info("Robot connection closed")


def main() -> None:
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
