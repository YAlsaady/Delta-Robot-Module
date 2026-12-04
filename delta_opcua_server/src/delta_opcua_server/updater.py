from __future__ import annotations

import asyncio
import logging

from delta_robot_control import DeltaRobotControl

from .nodes import DeltaRobotNodes

logger = logging.getLogger(__name__)


async def _to_thread(function, *args):
    return await asyncio.to_thread(function, *args)


async def update_once(nodes: DeltaRobotNodes, robot: DeltaRobotControl) -> None:
    await nodes.status.is_connected.write_value(bool(robot.is_connected))

    try:
        await nodes.status.is_enabled.write_value(await _to_thread(robot.is_enabled))
        await nodes.status.is_referenced.write_value(await _to_thread(robot.is_referenced))
        await nodes.status.is_moving.write_value(await _to_thread(robot.is_moving))
        await nodes.status.is_busy.write_value(await _to_thread(robot.is_busy))
        await nodes.status.has_error.write_value(await _to_thread(robot.has_error))
        await nodes.status.is_program_running.write_value(await _to_thread(robot.is_program_running))
        await nodes.status.is_stop_requested.write_value(await _to_thread(robot.is_stop_requested))
        await nodes.status.is_zero_torque.write_value(await _to_thread(robot.is_zero_torque))
        await nodes.status.is_operating_okay.write_value(await _to_thread(robot.is_operating_okay))

        position = await _to_thread(robot.get_cartesian_position)
        await nodes.position.x.write_value(float(position.x))
        await nodes.position.y.write_value(float(position.y))
        await nodes.position.z.write_value(float(position.z))

        await nodes.motion.velocity.write_value(float(await _to_thread(robot.get_velocity)))
        await nodes.motion.override_velocity.write_value(
            float(await _to_thread(robot.get_override_velocity))
        )

        await nodes.program.current_program_name.write_value(
            str(await _to_thread(robot.get_current_program_name))
        )
        await nodes.program.current_program_step.write_value(
            int(await _to_thread(robot.get_current_program_step))
        )
        await nodes.program.program_step_count.write_value(
            int(await _to_thread(robot.get_program_step_count))
        )
        await nodes.program.program_progress.write_value(
            float(await _to_thread(robot.get_program_progress))
        )
        await nodes.status.last_error.write_value(
            str(await _to_thread(robot.get_last_error) or "")
        )

        await nodes.diagnostics.voltage.write_value(float(await _to_thread(robot.get_voltage)))
        await nodes.diagnostics.current_total.write_value(
            int(await _to_thread(robot.get_current_total))
        )
        await nodes.diagnostics.work_load.write_value(float(await _to_thread(robot.get_work_load)))
        await nodes.diagnostics.uptime_motion.write_value(
            int(await _to_thread(robot.get_uptime_motion))
        )

        electronics_temperatures = await _to_thread(robot.get_joint_electronics_temperatures)
        await nodes.diagnostics.joint_electronics_temperature_1.write_value(
            float(electronics_temperatures[0])
        )
        await nodes.diagnostics.joint_electronics_temperature_2.write_value(
            float(electronics_temperatures[1])
        )
        await nodes.diagnostics.joint_electronics_temperature_3.write_value(
            float(electronics_temperatures[2])
        )

        motor_temperatures = await _to_thread(robot.get_joint_motor_temperatures)
        await nodes.diagnostics.joint_motor_temperature_1.write_value(float(motor_temperatures[0]))
        await nodes.diagnostics.joint_motor_temperature_2.write_value(float(motor_temperatures[1]))
        await nodes.diagnostics.joint_motor_temperature_3.write_value(float(motor_temperatures[2]))

        await nodes.endeffector.has_endeffector.write_value(
            bool(await _to_thread(robot.has_endeffector))
        )

        await nodes.endeffector.is_connected.write_value(
            bool(await _to_thread(robot.is_endeffector_connected))
        )

        await nodes.endeffector.is_moving.write_value(
            bool(await _to_thread(robot.is_endeffector_moving))
        )

        await nodes.endeffector.opening.write_value(
            int(await _to_thread(robot.get_endeffector_opening))
        )

        await nodes.endeffector.orientation.write_value(
            int(await _to_thread(robot.get_endeffector_orientation))
        )

        await nodes.endeffector.vacuum.write_value(
            int(await _to_thread(robot.get_endeffector_vacuum))
        )

        await nodes.execution.is_busy.write_value(
            bool(await _to_thread(robot.is_busy))
        )

    except Exception as exc:
        logger.exception("Failed to update OPC UA variables: %s", exc)
        await nodes.status.last_error.write_value(str(exc))


async def update_loop(
    nodes: DeltaRobotNodes,
    robot: DeltaRobotControl,
    update_interval_s: float,
) -> None:
    while True:
        await update_once(nodes, robot)
        await asyncio.sleep(update_interval_s)
