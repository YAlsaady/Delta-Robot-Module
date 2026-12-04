from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Callable

from asyncua import ua
from asyncua.common.methods import uamethod

from delta_robot_control import DeltaRobotControl

from .nodes import DeltaRobotNodes, set_description

logger = logging.getLogger(__name__)


def _arg(name: str, data_type: int, description: str) -> ua.Argument:
    argument = ua.Argument()
    argument.Name = name
    argument.DataType = ua.NodeId(data_type)
    argument.ValueRank = -1

    localized = ua.LocalizedText()
    localized.Text = description
    localized.Locale = "en"
    argument.Description = localized

    return argument


def _bool_output(description: str) -> ua.Argument:
    return _arg("Success", ua.ObjectIds.Boolean, description)


async def _run_bool(function: Callable, *args) -> bool:
    try:
        result = await asyncio.to_thread(function, *args)

        if result is None:
            return True

        return bool(result)

    except Exception as exc:
        logger.exception("OPC UA method failed: %s", exc)
        return False


async def _add_method(
    parent: Any,
    namespace_index: int,
    node_id_name: str,
    browse_name: str,
    method: Callable,
    input_args: list[ua.Argument],
    output_args: list[ua.Argument],
    description: str,
) -> Any:
    method_node = await parent.add_method(
        ua.NodeId(node_id_name, namespace_index),
        ua.QualifiedName(browse_name, namespace_index),
        method,
        input_args,
        output_args,
    )
    await set_description(method_node, description)
    return method_node


async def register_methods(
    nodes: DeltaRobotNodes,
    robot: DeltaRobotControl,
    namespace_index: int,
    program_dir: Path,
) -> None:
    @uamethod
    async def enable(parent) -> bool:
        return await _run_bool(robot.enable)

    @uamethod
    async def disable(parent) -> bool:
        return await _run_bool(robot.disable)

    @uamethod
    async def reset(parent) -> bool:
        return await _run_bool(robot.reset)

    @uamethod
    async def reference_all(parent) -> bool:
        return await _run_bool(robot.reference_all)

    @uamethod
    async def set_zero_torque(parent, enable_zero_torque: bool) -> bool:
        return await _run_bool(robot.set_zero_torque, bool(enable_zero_torque))

    @uamethod
    async def move_cartesian(
        parent,
        x: float,
        y: float,
        z: float,
        relative: bool,
        velocity: float,
    ) -> bool:
        velocity_value = None if velocity < 0 else float(velocity)
        return await _run_bool(
            robot.move_cartesian,
            float(x),
            float(y),
            float(z),
            bool(relative),
            velocity_value,
        )

    @uamethod
    async def move_axial(
        parent,
        a1: float,
        a2: float,
        a3: float,
        relative: bool,
        velocity: float,
    ) -> bool:
        velocity_value = None if velocity < 0 else float(velocity)
        return await _run_bool(
            robot.move_axial,
            float(a1),
            float(a2),
            float(a3),
            bool(relative),
            velocity_value,
        )

    @uamethod
    async def stop_motion(parent) -> bool:
        return await _run_bool(robot.stop_motion)

    @uamethod
    async def set_velocity(parent, velocity: float) -> bool:
        return await _run_bool(robot.set_velocity, float(velocity))

    @uamethod
    async def set_override_velocity(parent, override_velocity: float) -> bool:
        return await _run_bool(robot.set_override_velocity, float(override_velocity))

    @uamethod
    async def run_program_file(parent, filepath: str) -> bool:
        return await _run_bool(robot.run_program_file, str(filepath))

    @uamethod
    async def stop_program(parent) -> bool:
        return await _run_bool(robot.stop_program)

    @uamethod
    async def connect_endeffector(parent) -> bool:
        return await _run_bool(robot.connect_endeffector)


    @uamethod
    async def disconnect_endeffector(parent) -> bool:
        return await _run_bool(robot.disconnect_endeffector)


    @uamethod
    async def open_endeffector(parent) -> bool:
        return await _run_bool(robot.open_endeffector)


    @uamethod
    async def close_endeffector(parent) -> bool:
        return await _run_bool(robot.close_endeffector)


    @uamethod
    async def rotate_endeffector(parent, orientation: int) -> bool:
        return await _run_bool(robot.rotate_endeffector, int(orientation))


    @uamethod
    async def set_vacuum(parent, vacuum: int) -> bool:
        return await _run_bool(robot.set_vacuum, int(vacuum))

    @uamethod
    async def prepare_card(parent, slot_num: int) -> bool:
        slot = int(slot_num)
        if slot < 1:
            logger.warning("PrepareCard rejected invalid slot number %s", slot_num)
            return False
        return await _run_bool(robot.run_program_file, program_dir / f"slot{slot}.json")

    @uamethod
    async def control_endeffector(
        parent,
        opening: int,
        orientation: int,
        vacuum: int,
    ) -> bool:
        return await _run_bool(
            robot.control_endeffector,
            int(opening),
            int(orientation),
            int(vacuum),
        )

    await _add_method(
        nodes.groups.control,
        namespace_index,
        "Enable",
        "Enable",
        enable,
        [],
        [_bool_output("True if the enable command was accepted.")],
        "Enable the robot controller if it is not already enabled.",
    )

    await _add_method(
        nodes.groups.control,
        namespace_index,
        "Disable",
        "Disable",
        disable,
        [],
        [_bool_output("True if the disable command was accepted.")],
        "Disable the robot controller if it is currently enabled.",
    )

    await _add_method(
        nodes.groups.control,
        namespace_index,
        "Reset",
        "Reset",
        reset,
        [],
        [_bool_output("True if the reset command was accepted.")],
        "Reset the robot controller.",
    )

    await _add_method(
        nodes.groups.control,
        namespace_index,
        "ReferenceAll",
        "ReferenceAll",
        reference_all,
        [],
        [_bool_output("True if the reference command was accepted.")],
        "Start referencing all robot axes.",
    )

    await _add_method(
        nodes.groups.control,
        namespace_index,
        "SetZeroTorque",
        "SetZeroTorque",
        set_zero_torque,
        [
            _arg(
                "EnableZeroTorque",
                ua.ObjectIds.Boolean,
                "True enables zero torque mode; False disables zero torque mode.",
            )
        ],
        [_bool_output("True if the zero torque command was accepted.")],
        "Enable or disable zero torque mode for manual robot movement.",
    )

    await _add_method(
        nodes.groups.motion,
        namespace_index,
        "MoveCartesian",
        "MoveCartesian",
        move_cartesian,
        [
            _arg("X", ua.ObjectIds.Double, "Target X position in millimetres."),
            _arg("Y", ua.ObjectIds.Double, "Target Y position in millimetres."),
            _arg("Z", ua.ObjectIds.Double, "Target Z position in millimetres."),
            _arg("Relative", ua.ObjectIds.Boolean, "True for relative movement; False for absolute movement."),
            _arg("Velocity", ua.ObjectIds.Double, "Velocity value. Use -1.0 to keep the current velocity."),
        ],
        [_bool_output("True if the movement command was accepted. False usually means busy.")],
        "Move the robot to a cartesian target position.",
    )

    await _add_method(
        nodes.groups.motion,
        namespace_index,
        "MoveAxial",
        "MoveAxial",
        move_axial,
        [
            _arg("A1", ua.ObjectIds.Double, "Target position of axis 1."),
            _arg("A2", ua.ObjectIds.Double, "Target position of axis 2."),
            _arg("A3", ua.ObjectIds.Double, "Target position of axis 3."),
            _arg("Relative", ua.ObjectIds.Boolean, "True for relative movement; False for absolute movement."),
            _arg("Velocity", ua.ObjectIds.Double, "Velocity value. Use -1.0 to keep the current velocity."),
        ],
        [_bool_output("True if the movement command was accepted. False usually means busy.")],
        "Move the robot axes to the target axis positions.",
    )

    await _add_method(
        nodes.groups.motion,
        namespace_index,
        "StopMotion",
        "StopMotion",
        stop_motion,
        [],
        [_bool_output("True if the stop command was accepted.")],
        "Stop or interrupt the current motion. The robot control package currently uses relative 0,0,0 as fallback.",
    )

    await _add_method(
        nodes.groups.motion,
        namespace_index,
        "SetVelocity",
        "SetVelocity",
        set_velocity,
        [
            _arg(
                "Velocity",
                ua.ObjectIds.Double,
                "MoveTo velocity. Cartesian movements interpret it as mm/s; axial movements as percent.",
            )
        ],
        [_bool_output("True if the velocity value was written.")],
        "Set the MoveTo velocity.",
    )

    await _add_method(
        nodes.groups.motion,
        namespace_index,
        "SetOverrideVelocity",
        "SetOverrideVelocity",
        set_override_velocity,
        [
            _arg(
                "OverrideVelocity",
                ua.ObjectIds.Double,
                "Global override velocity in percent. Valid range: 0.0 to 100.0.",
            )
        ],
        [_bool_output("True if the override velocity value was written.")],
        "Set the global override velocity.",
    )

    await _add_method(
        nodes.groups.program,
        namespace_index,
        "RunProgramFile",
        "RunProgramFile",
        run_program_file,
        [
            _arg(
                "Filepath",
                ua.ObjectIds.String,
                "Path to the JSON robot program file. Called sub-programs are resolved before execution.",
            )
        ],
        [_bool_output("True if the program was started.")],
        "Load and start a JSON robot program in the background.",
    )
    await _add_method(
        nodes.groups.program,
        namespace_index,
        "StopProgram",
        "StopProgram",
        stop_program,
        [],
        [_bool_output("True if the stop request was accepted.")],
        "Request stopping the currently running program.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "ConnectEndeffector",
        "ConnectEndeffector",
        connect_endeffector,
        [],
        [_bool_output("True if the endeffector serial connection was opened.")],
        "Open the serial connection to the endeffector.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "DisconnectEndeffector",
        "DisconnectEndeffector",
        disconnect_endeffector,
        [],
        [_bool_output("True if the disconnect command was accepted.")],
        "Close the serial connection to the endeffector.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "OpenEndeffector",
        "OpenEndeffector",
        open_endeffector,
        [],
        [_bool_output("True if the open command was sent.")],
        "Open the gripper fully.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "CloseEndeffector",
        "CloseEndeffector",
        close_endeffector,
        [],
        [_bool_output("True if the close command was sent.")],
        "Close the gripper fully.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "RotateEndeffector",
        "RotateEndeffector",
        rotate_endeffector,
        [
            _arg(
                "Orientation",
                ua.ObjectIds.Int64,
                "Target orientation in degrees. Valid range: 0 to 180.",
            )
        ],
        [_bool_output("True if the rotate command was sent.")],
        "Rotate the endeffector to the target orientation.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "SetVacuum",
        "SetVacuum",
        set_vacuum,
        [
            _arg(
                "Vacuum",
                ua.ObjectIds.Int64,
                "Vacuum command. 0=Off, 1=On, 2=Drop.",
            )
        ],
        [_bool_output("True if the vacuum command was sent.")],
        "Set the vacuum command of the endeffector.",
    )

    await _add_method(
        nodes.groups.endeffector,
        namespace_index,
        "ControlEndeffector",
        "ControlEndeffector",
        control_endeffector,
        [
            _arg(
                "Opening",
                ua.ObjectIds.Int64,
                "Target opening in percent. Valid range: 0 to 100.",
            ),
            _arg(
                "Orientation",
                ua.ObjectIds.Int64,
                "Target orientation in degrees. Use -1 to keep the current orientation.",
            ),
            _arg(
                "Vacuum",
                ua.ObjectIds.Int64,
                "Vacuum command. 0=Off, 1=On, 2=Drop.",
            ),
        ],
        [_bool_output("True if the endeffector command was sent.")],
        "Control opening, orientation and vacuum state of the endeffector.",
    )


    await _add_method(
        nodes.groups.execution,
        namespace_index,
        "PrepareCard",
        "PrepareCard",
        prepare_card,
        [
            _arg(
                "Slot Number",
                ua.ObjectIds.Int64,
                "Card slot to pick from (1 or higher). Runs slot<N>.json from the program directory.",
            )
        ],
        [_bool_output("True if the program was started.")],
        "Pick a card from the given slot and place it by running the slot program in the background.",
    )

