from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from asyncua import Server, ua


@dataclass
class StatusNodes:
    is_connected: Any
    is_enabled: Any
    is_referenced: Any
    is_moving: Any
    is_busy: Any
    is_program_running: Any
    is_stop_requested: Any
    is_zero_torque: Any
    is_operating_okay: Any
    has_error: Any
    last_error: Any


@dataclass
class PositionNodes:
    x: Any
    y: Any
    z: Any


@dataclass
class MotionNodes:
    velocity: Any
    override_velocity: Any


@dataclass
class ProgramNodes:
    current_program_name: Any
    current_program_step: Any
    program_step_count: Any
    program_progress: Any


@dataclass
class DiagnosticsNodes:
    voltage: Any
    current_total: Any
    work_load: Any
    uptime_motion: Any
    joint_electronics_temperature_1: Any
    joint_electronics_temperature_2: Any
    joint_electronics_temperature_3: Any
    joint_motor_temperature_1: Any
    joint_motor_temperature_2: Any
    joint_motor_temperature_3: Any


@dataclass
class GroupNodes:
    root: Any
    status: Any
    position: Any
    motion: Any
    program: Any
    control: Any
    diagnostics: Any
    endeffector: Any
    execution: Any

@dataclass
class EndeffectorNodes:
    has_endeffector: Any
    is_connected: Any
    is_moving: Any
    opening: Any
    orientation: Any
    vacuum: Any

@dataclass
class DeltaRobotNodes:
    groups: GroupNodes
    status: StatusNodes
    position: PositionNodes
    motion: MotionNodes
    program: ProgramNodes
    diagnostics: DiagnosticsNodes
    endeffector: EndeffectorNodes
    execution: OrderExecutionNodes

@dataclass
class OrderExecutionNodes:
    is_busy: Any

def _localized_text(text: str) -> ua.LocalizedText:
    localized = ua.LocalizedText()
    localized.Text = text
    localized.Locale = "en"
    return localized


async def set_description(node: Any, description: str) -> None:
    await node.write_attribute(
        ua.AttributeIds.Description,
        ua.DataValue(
            ua.Variant(
                _localized_text(description),
                ua.VariantType.LocalizedText,
            )
        ),
    )


async def add_object(parent: Any, namespace_index: ua.Int16, name: ua.String, description: str) -> Any:
    node = await parent.add_object(
        ua.NodeId(name, namespace_index),
        ua.QualifiedName(name, namespace_index),
    )
    await set_description(node, description)
    return node


async def add_variable(
    parent: Any,
    namespace_index: ua.Int16,
    name: ua.String,
    initial_value,
    variant_type: ua.VariantType,
    description: str,
) -> Any:
    node = await parent.add_variable(
        ua.NodeId(name, namespace_index),
        ua.QualifiedName(name, namespace_index),
        initial_value,
        variant_type,
    )
    await set_description(node, description)
    return node


async def create_nodes(server: Server, namespace_index: int) -> DeltaRobotNodes:
    objects = server.nodes.objects

    root = await add_object(
        objects,
        namespace_index,
        "DeltaRobot",
        "Root object for the igus Delta Robot OPC UA interface.",
    )

    status_group = await add_object(
        root,
        namespace_index,
        "Status",
        "Robot state and program state information.",
    )

    position_group = await add_object(
        root,
        namespace_index,
        "Position",
        "Current cartesian robot position in millimetres.",
    )

    motion_group = await add_object(
        root,
        namespace_index,
        "Motion",
        "Motion configuration variables and movement methods.",
    )

    program_group = await add_object(
        root,
        namespace_index,
        "Program",
        "Program execution state and program control methods.",
    )

    control_group = await add_object(
        root,
        namespace_index,
        "Control",
        "Basic robot controller methods such as enable, disable, reset and reference.",
    )

    diagnostics_group = await add_object(
        root,
        namespace_index,
        "Diagnostics",
        "Electrical, temperature and controller load diagnostics.",
    )

    endeffector_group = await add_object(
        root,
        namespace_index,
        "Endeffector",
        "Serial controlled endeffector connected through ESP32.",
    )

    order_execution_group = await add_object(
        root,
        namespace_index,
        "OrderExecution",
        "Methods and Vairable relvant for order execution",
    )

    status = StatusNodes(
        is_connected=await add_variable(
            status_group,
            namespace_index,
            "IsConnected",
            False,
            ua.VariantType.Boolean,
            "True if the Modbus TCP connection to the robot controller is open.",
        ),
        is_enabled=await add_variable(
            status_group,
            namespace_index,
            "IsEnabled",
            False,
            ua.VariantType.Boolean,
            "True if the robot controller is enabled.",
        ),
        is_referenced=await add_variable(
            status_group,
            namespace_index,
            "IsReferenced",
            False,
            ua.VariantType.Boolean,
            "True if all robot axes are referenced.",
        ),
        is_moving=await add_variable(
            status_group,
            namespace_index,
            "IsMoving",
            False,
            ua.VariantType.Boolean,
            "True if the robot is currently executing a movement.",
        ),
        is_busy=await add_variable(
            status_group,
            namespace_index,
            "IsBusy",
            False,
            ua.VariantType.Boolean,
            "True if the robot is reserved by a running program or protected internal sequence.",
        ),
        is_program_running=await add_variable(
            status_group,
            namespace_index,
            "IsProgramRunning",
            False,
            ua.VariantType.Boolean,
            "True if a JSON robot program is currently running.",
        ),
        is_stop_requested=await add_variable(
            status_group,
            namespace_index,
            "IsStopRequested",
            False,
            ua.VariantType.Boolean,
            "True if a stop request for the running program has been issued.",
        ),
        is_zero_torque=await add_variable(
            status_group,
            namespace_index,
            "IsZeroTorque",
            False,
            ua.VariantType.Boolean,
            "True if zero torque mode is active.",
        ),
        is_operating_okay=await add_variable(
            status_group,
            namespace_index,
            "IsOperatingOkay",
            False,
            ua.VariantType.Boolean,
            "True if the robot controller reports normal operating state.",
        ),
        has_error=await add_variable(
            status_group,
            namespace_index,
            "HasError",
            False,
            ua.VariantType.Boolean,
            "did the robot control reported any errors",
        ),
        last_error=await add_variable(
            status_group,
            namespace_index,
            "LastError",
            "",
            ua.VariantType.String,
            "Last error message reported by the robot control library.",
        ),
    )

    position = PositionNodes(
        x=await add_variable(
            position_group,
            namespace_index,
            "X",
            0.0,
            ua.VariantType.Double,
            "Current cartesian X position in millimetres.",
        ),
        y=await add_variable(
            position_group,
            namespace_index,
            "Y",
            0.0,
            ua.VariantType.Double,
            "Current cartesian Y position in millimetres.",
        ),
        z=await add_variable(
            position_group,
            namespace_index,
            "Z",
            0.0,
            ua.VariantType.Double,
            "Current cartesian Z position in millimetres.",
        ),
    )

    motion = MotionNodes(
        velocity=await add_variable(
            motion_group,
            namespace_index,
            "Velocity",
            0.0,
            ua.VariantType.Double,
            "MoveTo velocity. Cartesian movements interpret this as mm/s; axial movements as percent.",
        ),
        override_velocity=await add_variable(
            motion_group,
            namespace_index,
            "OverrideVelocity",
            0.0,
            ua.VariantType.Double,
            "Global override velocity in percent.",
        ),
    )

    program = ProgramNodes(
        current_program_name=await add_variable(
            program_group,
            namespace_index,
            "CurrentProgramName",
            "",
            ua.VariantType.String,
            "Name of the currently running or last started JSON program.",
        ),
        current_program_step=await add_variable(
            program_group,
            namespace_index,
            "CurrentProgramStep",
            0,
            ua.VariantType.Int64,
            "Current program step number.",
        ),
        program_step_count=await add_variable(
            program_group,
            namespace_index,
            "ProgramStepCount",
            0,
            ua.VariantType.Int64,
            "Total number of resolved program steps, including called sub-programs.",
        ),
        program_progress=await add_variable(
            program_group,
            namespace_index,
            "ProgramProgress",
            0.0,
            ua.VariantType.Double,
            "Current program progress in percent.",
        ),
    )

    diagnostics = DiagnosticsNodes(
        voltage=await add_variable(
            diagnostics_group,
            namespace_index,
            "Voltage",
            0.0,
            ua.VariantType.Double,
            "Controller voltage in volts.",
        ),
        current_total=await add_variable(
            diagnostics_group,
            namespace_index,
            "CurrentTotal",
            0,
            ua.VariantType.Int64,
            "Total controller current in milliamps.",
        ),
        work_load=await add_variable(
            diagnostics_group,
            namespace_index,
            "WorkLoad",
            0.0,
            ua.VariantType.Double,
            "Controller work load in percent.",
        ),
        uptime_motion=await add_variable(
            diagnostics_group,
            namespace_index,
            "UptimeMotion",
            0,
            ua.VariantType.Int64,
            "Total motion uptime in minutes.",
        ),
        joint_electronics_temperature_1=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointElectronicsTemperature1",
            0.0,
            ua.VariantType.Double,
            "Electronics temperature of robot joint 1 in degree Celsius.",
        ),
        joint_electronics_temperature_2=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointElectronicsTemperature2",
            0.0,
            ua.VariantType.Double,
            "Electronics temperature of robot joint 2 in degree Celsius.",
        ),
        joint_electronics_temperature_3=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointElectronicsTemperature3",
            0.0,
            ua.VariantType.Double,
            "Electronics temperature of robot joint 3 in degree Celsius.",
        ),
        joint_motor_temperature_1=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointMotorTemperature1",
            0.0,
            ua.VariantType.Double,
            "Motor temperature of robot joint 1 in degree Celsius.",
        ),
        joint_motor_temperature_2=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointMotorTemperature2",
            0.0,
            ua.VariantType.Double,
            "Motor temperature of robot joint 2 in degree Celsius.",
        ),
        joint_motor_temperature_3=await add_variable(
            diagnostics_group,
            namespace_index,
            "JointMotorTemperature3",
            0.0,
            ua.VariantType.Double,
            "Motor temperature of robot joint 3 in degree Celsius.",
        ),
    )

    endeffector = EndeffectorNodes(
        has_endeffector=await add_variable(
            endeffector_group,
            namespace_index,
            "HasEndeffector",
            False,
            ua.VariantType.Boolean,
            "True if an endeffector instance is assigned to the robot control.",
        ),
        is_connected=await add_variable(
            endeffector_group,
            namespace_index,
            "IsEndeffectorConnected",
            False,
            ua.VariantType.Boolean,
            "True if the serial connection to the endeffector is open.",
        ),
        is_moving=await add_variable(
            endeffector_group,
            namespace_index,
            "IsEndeffectorMoving",
            False,
            ua.VariantType.Boolean,
            "True if the endeffector is assumed to still be moving.",
        ),
        opening=await add_variable(
            endeffector_group,
            namespace_index,
            "Opening",
            0,
            ua.VariantType.Int64,
            "Current gripper opening in percent.",
        ),
        orientation=await add_variable(
            endeffector_group,
            namespace_index,
            "Orientation",
            0,
            ua.VariantType.Int64,
            "Current endeffector orientation in degrees.",
        ),
        vacuum=await add_variable(
            endeffector_group,
            namespace_index,
            "Vacuum",
            0,
            ua.VariantType.Int64,
            "Current vacuum command. 0=Off, 1=On, 2=Drop.",
        ),
    )

    execution = OrderExecutionNodes(
        is_busy=await add_variable(
            order_execution_group,
            namespace_index,
            "IsBusyExec",
            False,
            ua.VariantType.Boolean,
            "True if the robot is reserved by a running program or protected internal sequence.",
        ),
    )


    return DeltaRobotNodes(
        groups=GroupNodes(
            root=root,
            status=status_group,
            position=position_group,
            motion=motion_group,
            program=program_group,
            control=control_group,
            diagnostics=diagnostics_group,
            endeffector=endeffector_group,
            execution=order_execution_group,
        ),
        status=status,
        position=position,
        motion=motion,
        program=program,
        diagnostics=diagnostics,
        endeffector=endeffector,
        execution=execution,
    )
