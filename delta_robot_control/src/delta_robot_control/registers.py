"""
Modbus address map for igus / Commonplace Robotics RobotControl V14.

This module contains only static Modbus metadata:
- coils
- input registers
- holding registers
- scaling information
- datatype information

It does not communicate with the robot directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, StrEnum


class Access(StrEnum):
    RO = "read_only"
    RW = "read_write"
    WO = "write_only"


class Action(StrEnum):
    NONE = "none"
    BOOL = "bool"
    RISING_EDGE = "rising_edge"


class RegisterType(StrEnum):
    BOOL = "bool"
    UINT16 = "uint16"
    INT16 = "int16"
    UINT32 = "uint32"
    INT32 = "int32"
    ENUM = "enum"
    BITFIELD = "bitfield"
    STRING = "string"


@dataclass(frozen=True)
class CoilSpec:
    address: int
    count: int
    access: Access
    action: Action
    description: str
    notes: str = ""


@dataclass(frozen=True)
class RegisterSpec:
    address: int
    count: int
    type: RegisterType
    description: str
    precision: str | None = None
    notes: str = ""


class Coil(IntEnum):
    # Configuration Info
    HAS_ROBOT_AXIS = 10
    HAS_EXTERNAL_AXIS = 11
    HAS_GRIPPER_AXIS = 12
    HAS_PLATFORM_AXIS = 13
    HAS_IO_MODULE = 14

    # Error and State Info - Module errors
    MODULE_NO_ERROR = 20
    MODULE_ERROR_TEMPERATURE_ALL_JOINTS = 21
    MODULE_ERROR_ESTOP_LOW_VOLTAGE = 22
    MODULE_ERROR_MOTOR_NOT_ENABLED = 23
    MODULE_ERROR_COMMUNICATION = 24
    MODULE_ERROR_POSITION_LAG = 25
    MODULE_ERROR_ENCODER = 26
    MODULE_ERROR_OVERCURRENT = 27
    MODULE_ERROR_DRIVER = 28
    MODULE_ERROR_BUS_DEAD = 29
    MODULE_ERROR_MODULE_DEAD = 30
    MODULE_ERROR_RESERVED_31 = 31
    MODULE_ERROR_RESERVED_32 = 32
    MODULE_ERROR_RESERVED_33 = 33
    MODULE_ERROR_RESERVED_34 = 34
    MODULE_ERROR_RESERVED_35 = 35
    MODULE_ERROR_RESERVED_36 = 36

    # Error and State Info - Kinematics errors
    KINEMATICS_NO_ERROR = 37
    KINEMATICS_JOINT_LIMIT_MIN = 38
    KINEMATICS_JOINT_LIMIT_MAX = 39
    KINEMATICS_CENTER_SINGULARITY = 40
    KINEMATICS_OUT_OF_REACH = 41
    KINEMATICS_WRIST_SINGULARITY = 42
    KINEMATICS_VIRTUAL_BOX_REACHED = 43
    KINEMATICS_MOTION_NOT_ALLOWED = 44
    KINEMATICS_RESERVED_45 = 45
    KINEMATICS_RESERVED_46 = 46
    KINEMATICS_RESERVED_47 = 47
    KINEMATICS_RESERVED_48 = 48
    KINEMATICS_RESERVED_49 = 49

    # Connection etc.
    CONNECT_DISCONNECT = 50
    SHUTDOWN_COMPUTER = 51
    RESET = 52
    ENABLE_DISABLE = 53
    IS_OPERATING_OKAY = 54

    # Referencing
    REFERENCE_ALL = 60
    REFERENCE_ROBOT_JOINT_1 = 61
    REFERENCE_ROBOT_JOINT_2 = 62
    REFERENCE_ROBOT_JOINT_3 = 63
    REFERENCE_ROBOT_JOINT_4 = 64
    REFERENCE_ROBOT_JOINT_5 = 65
    REFERENCE_ROBOT_JOINT_6 = 66
    REFERENCE_EXTERNAL_JOINT_1 = 67
    REFERENCE_EXTERNAL_JOINT_2 = 68
    REFERENCE_EXTERNAL_JOINT_3 = 69
    REFERENCE_GRIPPER_JOINT_1 = 70
    REFERENCE_GRIPPER_JOINT_2 = 71
    REFERENCE_GRIPPER_JOINT_3 = 72
    SET_ALL_JOINTS_TO_ZERO = 73
    START_REFERENCING_PROGRAM = 74

    # Position + Motion
    START_MOVETO_CART = 100
    START_MOVETO_CART_RELATIVE_BASE = 101
    START_MOVETO_CART_RELATIVE_TOOL = 102
    START_MOVETO_JOINT = 103
    START_MOVETO_JOINT_RELATIVE = 104
    STOP_MOVETO_MOTION = 107
    ZERO_TORQUE_MODE_AVAILABLE = 110
    ZERO_TORQUE_MODE_ENABLE = 111
    IS_MOVING = 112

    # Program
    IS_ROBOT_PROGRAM_LOADED = 120
    IS_LOGIC_PROGRAM_LOADED = 121
    START_PROGRAM = 122
    PAUSE_PROGRAM = 123
    STOP_PROGRAM = 124

    # Program selection
    NEXT_DIRECTORY_ENTRY = 130
    PREVIOUS_DIRECTORY_ENTRY = 131
    IS_DIRECTORY_ENTRY_FILE = 132
    LOAD_SELECTED_PROGRAM_OR_OPEN_DIRECTORY = 133
    GO_TO_BASE_DIRECTORY = 134
    UNLOAD_ROBOT_PROGRAM = 135
    UNLOAD_LOGIC_PROGRAM = 136

    # Teach programming
    SAVE_PROGRAM = 140
    REMOVE_LAST_COMMAND = 141
    ADD_JOINT_COMMAND = 142
    ADD_LINEAR_COMMAND = 143

    # I/O
    GSIG_START = 200
    DOUT_START = 300
    DIN_START = 364


class InputRegister(IntEnum):
    # Software Info
    SOFTWARE_ID = 0
    SOFTWARE_VERSION_MAJOR = 1
    SOFTWARE_VERSION_MINOR = 2
    MODBUS_MAPPING_VERSION = 3

    # Statistics
    UPTIME_COMPLETE = 4
    UPTIME_LAST = 6
    UPTIME_ENABLED = 8
    UPTIME_MOTION = 10
    PROGRAM_STARTS = 12
    CYCLE_TIME_TARGET = 13
    CYCLE_TIME_MAX = 14
    CYCLE_FREQUENCY_AVERAGE = 15
    WORK_LOAD = 16

    # Configuration Info
    COUNT_ROBOT_JOINTS = 20
    COUNT_EXTERNAL_AXES = 21
    COUNT_GRIPPER_JOINTS = 22
    COUNT_PLATFORM_AXES = 23
    COUNT_IO_MODULES = 24

    # Error and State Info
    MODULE_ERROR_CODES_ROBOT_AXIS = 25
    MODULE_ERROR_CODES_EXTERNAL_AXIS = 31
    MODULE_ERROR_CODES_GRIPPER_AXIS = 34
    MODULE_ERROR_CODES_PLATFORM_AXIS = 37
    MODULE_ERROR_CODES_IO_MODULES = 41

    TEMPERATURE_ROBOT_JOINT_ELECTRONICS = 44
    TEMPERATURE_EXTERNAL_AXIS_ELECTRONICS = 50
    TEMPERATURE_GRIPPER_JOINT_ELECTRONICS = 53
    TEMPERATURE_PLATFORM_AXIS_ELECTRONICS = 56

    TEMPERATURE_ROBOT_JOINT_MOTORS = 60
    TEMPERATURE_EXTERNAL_AXIS_MOTORS = 66
    TEMPERATURE_GRIPPER_JOINT_MOTORS = 69
    TEMPERATURE_PLATFORM_AXIS_MOTORS = 72

    CURRENTS_ROBOT_JOINTS = 76
    CURRENTS_EXTERNAL_AXIS = 82
    CURRENTS_GRIPPER_JOINTS = 85
    CURRENTS_PLATFORM_AXIS = 88
    VOLTAGE = 92
    CURRENT_TOTAL = 93
    BATTERY_CHARGE = 94
    KINEMATICS_ERROR_CODE = 95

    # Connection etc.
    OPERATION_MODE = 96

    # Position + Motion
    CURRENT_POSITION_CARTESIAN = 130
    CURRENT_ORIENTATION_CARTESIAN = 136
    CURRENT_POSITION_ROBOT_JOINTS = 142
    CURRENT_POSITION_EXTERNAL_AXIS = 154
    CURRENT_POSITION_GRIPPER_JOINTS = 160
    CURRENT_POSITION_PLATFORM_CARTESIAN = 174
    CURRENT_ORIENTATION_PLATFORM_CARTESIAN = 178

    # Program
    PROGRAM_RUN_STATE = 260
    REPLAY_MODE = 261
    LOADED_ROBOT_PROGRAMS_COUNT = 262
    CURRENTLY_EXECUTED_ROBOT_PROGRAM_NUMBER = 263
    COUNT_COMMANDS_IN_CURRENT_PROGRAM = 264
    CURRENTLY_EXECUTED_COMMAND_NUMBER = 265
    REASON_FOR_LAST_PROGRAM_STOP_PAUSE = 266
    NAME_LOADED_ROBOT_PROGRAM = 267
    NAME_LOADED_LOGIC_PROGRAM = 299

    # Program selection
    COUNT_ENTRIES_IN_CURRENT_DIRECTORY = 331
    NUMBER_SELECTED_DIRECTORY_ENTRY = 332
    NAME_SELECTED_DIRECTORY_ENTRY = 333
    NAME_CURRENT_DIRECTORY = 365

    # Info message
    INFO_ERROR_MESSAGE_SHORT = 400

    # Program variables
    READABLE_NUMBER_VARIABLES = 440
    READABLE_POSITION_VARIABLES = 456


class HoldingRegister(IntEnum):
    # I/O
    GSIG = 200
    DOUT = 207

    # Position + Motion
    TARGET_POSITION_CARTESIAN = 130
    TARGET_ORIENTATION_CARTESIAN = 136
    TARGET_POSITION_ROBOT_JOINTS = 142
    TARGET_POSITION_EXTERNAL_AXIS = 154
    TARGET_POSITION_PLATFORM_CARTESIAN = 174
    TARGET_ORIENTATION_PLATFORM_CARTESIAN = 178
    VELOCITY_FOR_MOVETO = 180
    TARGET_VELOCITIES_EXTERNAL_AXES = 181
    OVERRIDE = 187
    JOG_MODE = 188

    # Program
    NAME_LOADED_ROBOT_PROGRAM = 267
    NAME_LOADED_LOGIC_PROGRAM = 299
    NUMBER_SELECTED_DIRECTORY_ENTRY = 332

    # Program variables
    WRITABLE_NUMBER_VARIABLES = 440
    WRITABLE_POSITION_VARIABLES = 456


COILS: dict[Coil, CoilSpec] = {
    # Configuration Info
    Coil.HAS_ROBOT_AXIS: CoilSpec(10, 1, Access.RO, Action.NONE, "Has robot axis"),
    Coil.HAS_EXTERNAL_AXIS: CoilSpec(11, 1, Access.RO, Action.NONE, "Has external axis"),
    Coil.HAS_GRIPPER_AXIS: CoilSpec(12, 1, Access.RO, Action.NONE, "Has gripper axis"),
    Coil.HAS_PLATFORM_AXIS: CoilSpec(13, 1, Access.RO, Action.NONE, "Has platform axis"),
    Coil.HAS_IO_MODULE: CoilSpec(14, 1, Access.RO, Action.NONE, "Has I/O module"),

    # Connection etc.
    Coil.CONNECT_DISCONNECT: CoilSpec(50, 1, Access.RW, Action.RISING_EDGE, "read: Is Connected, edge toggles: Connect / Disconnect", "not implemented"),
    Coil.SHUTDOWN_COMPUTER: CoilSpec(51, 1, Access.RW, Action.RISING_EDGE, "Shutdown computer (power off)"),
    Coil.RESET: CoilSpec(52, 1, Access.RW, Action.RISING_EDGE, "Reset"),
    Coil.ENABLE_DISABLE: CoilSpec(53, 1, Access.RW, Action.RISING_EDGE, "read: Is Enabled, edge toggles: Enable / Disable", "TinyCtrl: Enable implies reset"),
    Coil.IS_OPERATING_OKAY: CoilSpec(54, 1, Access.RO, Action.NONE, "Is operating okay", "true if opMode=standard"),

    # Referencing
    Coil.REFERENCE_ALL: CoilSpec(60, 1, Access.RW, Action.RISING_EDGE, "read: Is referenced, edge: reference all"),
    Coil.REFERENCE_ROBOT_JOINT_1: CoilSpec(61, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 1"),
    Coil.REFERENCE_ROBOT_JOINT_2: CoilSpec(62, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 2"),
    Coil.REFERENCE_ROBOT_JOINT_3: CoilSpec(63, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 3"),
    Coil.REFERENCE_ROBOT_JOINT_4: CoilSpec(64, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 4"),
    Coil.REFERENCE_ROBOT_JOINT_5: CoilSpec(65, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 5"),
    Coil.REFERENCE_ROBOT_JOINT_6: CoilSpec(66, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference robot joint 6"),
    Coil.REFERENCE_EXTERNAL_JOINT_1: CoilSpec(67, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference external joint 1"),
    Coil.REFERENCE_EXTERNAL_JOINT_2: CoilSpec(68, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference external joint 2"),
    Coil.REFERENCE_EXTERNAL_JOINT_3: CoilSpec(69, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference external joint 3"),
    Coil.REFERENCE_GRIPPER_JOINT_1: CoilSpec(70, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference gripper joint 1"),
    Coil.REFERENCE_GRIPPER_JOINT_2: CoilSpec(71, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference gripper joint 2"),
    Coil.REFERENCE_GRIPPER_JOINT_3: CoilSpec(72, 1, Access.RW, Action.RISING_EDGE, "read: IsRefd, edge: reference gripper joint 3"),
    Coil.SET_ALL_JOINTS_TO_ZERO: CoilSpec(73, 1, Access.RW, Action.RISING_EDGE, "Set all joints to zero"),
    Coil.START_REFERENCING_PROGRAM: CoilSpec(74, 1, Access.RW, Action.RISING_EDGE, "Start referencing program, then reference all", "Robot must be referenced and enabled"),

    # Position + Motion
    Coil.START_MOVETO_CART: CoilSpec(100, 1, Access.RW, Action.RISING_EDGE, "Start MoveTo cart"),
    Coil.START_MOVETO_CART_RELATIVE_BASE: CoilSpec(101, 1, Access.RW, Action.RISING_EDGE, "Start MoveTo cart relative base"),
    Coil.START_MOVETO_CART_RELATIVE_TOOL: CoilSpec(102, 1, Access.RW, Action.RISING_EDGE, "Start MoveTo cart relative tool"),
    Coil.START_MOVETO_JOINT: CoilSpec(103, 1, Access.RW, Action.RISING_EDGE, "Start MoveTo joint"),
    Coil.START_MOVETO_JOINT_RELATIVE: CoilSpec(104, 1, Access.RW, Action.RISING_EDGE, "Start MoveTo joint relative"),
    Coil.ZERO_TORQUE_MODE_AVAILABLE: CoilSpec(110, 1, Access.RO, Action.NONE, "Zero Torque mode (teach by hand) available"),
    Coil.ZERO_TORQUE_MODE_ENABLE: CoilSpec(111, 1, Access.RW, Action.BOOL, "Zero Torque mode (teach by hand) is enabled / enable", "Requires reset after disable"),
    Coil.IS_MOVING: CoilSpec(112, 1, Access.RO, Action.NONE, "Is Moving", "Program running, MoveTo or jog"),

    # Program
    Coil.IS_ROBOT_PROGRAM_LOADED: CoilSpec(120, 1, Access.RO, Action.NONE, "Is robot program loaded"),
    Coil.IS_LOGIC_PROGRAM_LOADED: CoilSpec(121, 1, Access.RO, Action.NONE, "Is logic program loaded"),
    Coil.START_PROGRAM: CoilSpec(122, 1, Access.RW, Action.RISING_EDGE, "read: Is program running, edge: start program"),
    Coil.PAUSE_PROGRAM: CoilSpec(123, 1, Access.RW, Action.RISING_EDGE, "read: Is program paused, edge: pause program"),
    Coil.STOP_PROGRAM: CoilSpec(124, 1, Access.RW, Action.RISING_EDGE, "read: Is program not running and not paused, edge: stop program"),

    # Program selection
    Coil.NEXT_DIRECTORY_ENTRY: CoilSpec(130, 1, Access.RW, Action.RISING_EDGE, "Next directory entry"),
    Coil.PREVIOUS_DIRECTORY_ENTRY: CoilSpec(131, 1, Access.RW, Action.RISING_EDGE, "Previous directory entry"),
    Coil.IS_DIRECTORY_ENTRY_FILE: CoilSpec(132, 1, Access.RO, Action.NONE, "Is directory entry a file?", "Does not validate content"),
    Coil.LOAD_SELECTED_PROGRAM_OR_OPEN_DIRECTORY: CoilSpec(133, 1, Access.RW, Action.RISING_EDGE, "Load selected program / open selected directory"),
    Coil.GO_TO_BASE_DIRECTORY: CoilSpec(134, 1, Access.RW, Action.RISING_EDGE, "Go to base directory"),
    Coil.UNLOAD_ROBOT_PROGRAM: CoilSpec(135, 1, Access.RW, Action.RISING_EDGE, "Unload robot program"),
    Coil.UNLOAD_LOGIC_PROGRAM: CoilSpec(136, 1, Access.RW, Action.RISING_EDGE, "Unload logic program"),

    # Teach programming
    Coil.SAVE_PROGRAM: CoilSpec(140, 1, Access.RW, Action.RISING_EDGE, "Save program", "not implemented"),
    Coil.REMOVE_LAST_COMMAND: CoilSpec(141, 1, Access.RW, Action.RISING_EDGE, "Remove last command from main program", "not implemented"),
    Coil.ADD_JOINT_COMMAND: CoilSpec(142, 1, Access.RW, Action.RISING_EDGE, "Add joint command from current position and MoveTo velocity", "not implemented"),
    Coil.ADD_LINEAR_COMMAND: CoilSpec(143, 1, Access.RW, Action.RISING_EDGE, "Add linear command from current position and MoveTo velocity", "not implemented"),

    # I/O ranges
    Coil.GSIG_START: CoilSpec(200, 100, Access.RW, Action.NONE, "Gsig range 200..299"),
    Coil.DOUT_START: CoilSpec(300, 64, Access.RW, Action.NONE, "Digital output range 300..363"),
    Coil.DIN_START: CoilSpec(364, 64, Access.RO, Action.NONE, "Digital input range 364..427"),
}


INPUT_REGISTERS: dict[InputRegister, RegisterSpec] = {
    # Software Info
    InputRegister.SOFTWARE_ID: RegisterSpec(0, 1, RegisterType.UINT16, "Software ID", notes="CPRog=902, TinyCtrl=980"),
    InputRegister.SOFTWARE_VERSION_MAJOR: RegisterSpec(1, 1, RegisterType.UINT16, "Software version major", notes="e.g. 12"),
    InputRegister.SOFTWARE_VERSION_MINOR: RegisterSpec(2, 1, RegisterType.UINT16, "Software version minor", notes="e.g. 6"),
    InputRegister.MODBUS_MAPPING_VERSION: RegisterSpec(3, 1, RegisterType.UINT16, "Modbus Mapping Version"),

    # Statistics
    InputRegister.UPTIME_COMPLETE: RegisterSpec(4, 2, RegisterType.UINT32, "Uptime complete", precision="minutes"),
    InputRegister.UPTIME_LAST: RegisterSpec(6, 2, RegisterType.UINT32, "Uptime last", precision="minutes"),
    InputRegister.UPTIME_ENABLED: RegisterSpec(8, 2, RegisterType.UINT32, "Uptime enabled", precision="minutes"),
    InputRegister.UPTIME_MOTION: RegisterSpec(10, 2, RegisterType.UINT32, "Uptime motion", precision="minutes"),
    InputRegister.PROGRAM_STARTS: RegisterSpec(12, 1, RegisterType.UINT16, "Program starts"),
    InputRegister.CYCLE_TIME_TARGET: RegisterSpec(13, 1, RegisterType.UINT16, "Cycle time target", precision="0.1 ms"),
    InputRegister.CYCLE_TIME_MAX: RegisterSpec(14, 1, RegisterType.UINT16, "Cycle time max, last 50 cycles", precision="0.1 ms"),
    InputRegister.CYCLE_FREQUENCY_AVERAGE: RegisterSpec(15, 1, RegisterType.UINT16, "Cycle frequency average", precision="0.01 Hz"),
    InputRegister.WORK_LOAD: RegisterSpec(16, 1, RegisterType.UINT16, "Work load", precision="0.01 %"),

    # Configuration Info
    InputRegister.COUNT_ROBOT_JOINTS: RegisterSpec(20, 1, RegisterType.UINT16, "Count of robot joints", notes="0..6"),
    InputRegister.COUNT_EXTERNAL_AXES: RegisterSpec(21, 1, RegisterType.UINT16, "Count of external axes", notes="0..3"),
    InputRegister.COUNT_GRIPPER_JOINTS: RegisterSpec(22, 1, RegisterType.UINT16, "Count of gripper joints", notes="0..3"),
    InputRegister.COUNT_PLATFORM_AXES: RegisterSpec(23, 1, RegisterType.UINT16, "Count of platform axes", notes="0..4"),
    InputRegister.COUNT_IO_MODULES: RegisterSpec(24, 1, RegisterType.UINT16, "Count of I/O modules", notes="0..3"),

    # Error and State Info
    InputRegister.MODULE_ERROR_CODES_ROBOT_AXIS: RegisterSpec(25, 6, RegisterType.BITFIELD, "Module error codes of robot axis", notes="Error codes of each axis"),
    InputRegister.MODULE_ERROR_CODES_EXTERNAL_AXIS: RegisterSpec(31, 3, RegisterType.BITFIELD, "Module error codes of external axis"),
    InputRegister.MODULE_ERROR_CODES_GRIPPER_AXIS: RegisterSpec(34, 3, RegisterType.BITFIELD, "Module error codes of gripper axis"),
    InputRegister.MODULE_ERROR_CODES_PLATFORM_AXIS: RegisterSpec(37, 4, RegisterType.BITFIELD, "Module error codes of platform axis"),
    InputRegister.MODULE_ERROR_CODES_IO_MODULES: RegisterSpec(41, 3, RegisterType.BITFIELD, "Module error codes of I/O modules"),
    InputRegister.TEMPERATURE_ROBOT_JOINT_ELECTRONICS: RegisterSpec(44, 6, RegisterType.INT16, "Temperatures of robot joint electronics", precision="0.1 °C"),
    InputRegister.TEMPERATURE_EXTERNAL_AXIS_ELECTRONICS: RegisterSpec(50, 3, RegisterType.INT16, "Temperatures of external axis electronics", precision="0.1 °C"),
    InputRegister.TEMPERATURE_GRIPPER_JOINT_ELECTRONICS: RegisterSpec(53, 3, RegisterType.INT16, "Temperatures of gripper joint electronics", precision="0.1 °C"),
    InputRegister.TEMPERATURE_PLATFORM_AXIS_ELECTRONICS: RegisterSpec(56, 4, RegisterType.INT16, "Temperatures of platform axis electronics", precision="0.1 °C"),
    InputRegister.TEMPERATURE_ROBOT_JOINT_MOTORS: RegisterSpec(60, 6, RegisterType.INT16, "Temperatures of robot joint motors", precision="0.1 °C", notes="only available for some robots"),
    InputRegister.TEMPERATURE_EXTERNAL_AXIS_MOTORS: RegisterSpec(66, 3, RegisterType.INT16, "Temperatures of external axis motors", precision="0.1 °C", notes="only available for some robots"),
    InputRegister.TEMPERATURE_GRIPPER_JOINT_MOTORS: RegisterSpec(69, 3, RegisterType.INT16, "Temperatures of gripper joints motors", precision="0.1 °C", notes="only available for some robots"),
    InputRegister.TEMPERATURE_PLATFORM_AXIS_MOTORS: RegisterSpec(72, 4, RegisterType.INT16, "Temperatures of platform axis motors", precision="0.1 °C", notes="only available for some robots"),
    InputRegister.CURRENTS_ROBOT_JOINTS: RegisterSpec(76, 6, RegisterType.UINT16, "Currents of robot joints", precision="mA"),
    InputRegister.CURRENTS_EXTERNAL_AXIS: RegisterSpec(82, 3, RegisterType.UINT16, "Currents of external axis", precision="mA"),
    InputRegister.CURRENTS_GRIPPER_JOINTS: RegisterSpec(85, 3, RegisterType.UINT16, "Currents of gripper joints", precision="mA"),
    InputRegister.CURRENTS_PLATFORM_AXIS: RegisterSpec(88, 4, RegisterType.UINT16, "Currents of platform axis", precision="mA"),
    InputRegister.VOLTAGE: RegisterSpec(92, 1, RegisterType.UINT16, "Voltage", precision="0.01 V"),
    InputRegister.CURRENT_TOTAL: RegisterSpec(93, 1, RegisterType.UINT16, "Current total", precision="mA"),
    InputRegister.BATTERY_CHARGE: RegisterSpec(94, 1, RegisterType.UINT16, "Battery charge", precision="0.1 %", notes="not implemented"),
    InputRegister.KINEMATICS_ERROR_CODE: RegisterSpec(95, 1, RegisterType.ENUM, "Kinematics - Error code"),
    InputRegister.OPERATION_MODE: RegisterSpec(96, 1, RegisterType.ENUM, "Operation mode", notes="Standard=0, serious fail=1, CAN bridge=2"),

    # Position + Motion
    InputRegister.CURRENT_POSITION_CARTESIAN: RegisterSpec(130, 6, RegisterType.INT32, "Current position cartesian", precision="0.01 mm"),
    InputRegister.CURRENT_ORIENTATION_CARTESIAN: RegisterSpec(136, 6, RegisterType.INT32, "Current orientation cartesian", precision="0.01 °"),
    InputRegister.CURRENT_POSITION_ROBOT_JOINTS: RegisterSpec(142, 12, RegisterType.INT32, "Current position robot joints", precision="0.01 units"),
    InputRegister.CURRENT_POSITION_EXTERNAL_AXIS: RegisterSpec(154, 6, RegisterType.INT32, "Current position external axis", precision="0.01 units"),
    InputRegister.CURRENT_POSITION_GRIPPER_JOINTS: RegisterSpec(160, 6, RegisterType.INT32, "Current position gripper joints", precision="0.01 units"),
    InputRegister.CURRENT_POSITION_PLATFORM_CARTESIAN: RegisterSpec(174, 4, RegisterType.INT32, "Current position platform cartesian", precision="0.01 mm", notes="not implemented"),
    InputRegister.CURRENT_ORIENTATION_PLATFORM_CARTESIAN: RegisterSpec(178, 2, RegisterType.INT32, "Current orientation platform cartesian", precision="0.01 °", notes="not implemented"),

    # Program
    InputRegister.PROGRAM_RUN_STATE: RegisterSpec(260, 1, RegisterType.ENUM, "Program RunState", notes="NotRunning=0, Running=1, Paused=2"),
    InputRegister.REPLAY_MODE: RegisterSpec(261, 1, RegisterType.ENUM, "Replay Mode", notes="Single=0, Repeat=1, Step=2, Fast=3; not used"),
    InputRegister.LOADED_ROBOT_PROGRAMS_COUNT: RegisterSpec(262, 1, RegisterType.UINT16, "Loaded robot programs count", notes="1 main program + number sub programs"),
    InputRegister.CURRENTLY_EXECUTED_ROBOT_PROGRAM_NUMBER: RegisterSpec(263, 1, RegisterType.INT16, "Currently executed robot program number", notes="0 = main program, 1..N for sub programs"),
    InputRegister.COUNT_COMMANDS_IN_CURRENT_PROGRAM: RegisterSpec(264, 1, RegisterType.UINT16, "Count of commands in currently executed program"),
    InputRegister.CURRENTLY_EXECUTED_COMMAND_NUMBER: RegisterSpec(265, 1, RegisterType.INT16, "Currently executed command number in program", notes="-1 / 0xffff when not running"),
    InputRegister.REASON_FOR_LAST_PROGRAM_STOP_PAUSE: RegisterSpec(266, 1, RegisterType.ENUM, "Reason for last program stop/pause", notes="see enum IPO Stop Reason"),
    InputRegister.NAME_LOADED_ROBOT_PROGRAM: RegisterSpec(267, 32, RegisterType.STRING, "Name of loaded robot program", notes="Up to 64 ASCII characters"),
    InputRegister.NAME_LOADED_LOGIC_PROGRAM: RegisterSpec(299, 32, RegisterType.STRING, "Name of loaded logic program", notes="Up to 64 ASCII characters"),
    InputRegister.COUNT_ENTRIES_IN_CURRENT_DIRECTORY: RegisterSpec(331, 1, RegisterType.UINT16, "Count of entries in current directory"),
    InputRegister.NUMBER_SELECTED_DIRECTORY_ENTRY: RegisterSpec(332, 1, RegisterType.UINT16, "Number of the selected directory entry"),
    InputRegister.NAME_SELECTED_DIRECTORY_ENTRY: RegisterSpec(333, 32, RegisterType.STRING, "Name of the selected directory entry", notes="Up to 64 ASCII characters"),
    InputRegister.NAME_CURRENT_DIRECTORY: RegisterSpec(365, 32, RegisterType.STRING, "Name of the current directory", notes="Up to 64 ASCII characters"),

    # Info message
    InputRegister.INFO_ERROR_MESSAGE_SHORT: RegisterSpec(400, 32, RegisterType.STRING, "Info/error message short", notes="Same as shown on teach pendant; up to 64 ASCII characters"),

    # Program variables
    InputRegister.READABLE_NUMBER_VARIABLES: RegisterSpec(440, 16, RegisterType.INT16, "Readable number variables mb_num_r1..mb_num_r16", notes="1 register per variable, value rounded to nearest integer"),
    InputRegister.READABLE_POSITION_VARIABLES: RegisterSpec(456, 256, RegisterType.INT16, "Readable position variables mb_pos_r1..mb_pos_r16", precision="0.1 mm / 0.1 °", notes="16 registers per variable; see enum conversion type"),
}


HOLDING_REGISTERS: dict[HoldingRegister, RegisterSpec] = {
    # I/O
    HoldingRegister.GSIG: RegisterSpec(200, 7, RegisterType.BITFIELD, "Gsig"),
    HoldingRegister.DOUT: RegisterSpec(207, 4, RegisterType.BITFIELD, "Dout"),

    # Position + Motion
    HoldingRegister.TARGET_POSITION_CARTESIAN: RegisterSpec(130, 6, RegisterType.INT32, "Target position cartesian", precision="0.01 mm"),
    HoldingRegister.TARGET_ORIENTATION_CARTESIAN: RegisterSpec(136, 6, RegisterType.INT16, "Target orientation cartesian", precision="0.01 °"),
    HoldingRegister.TARGET_POSITION_ROBOT_JOINTS: RegisterSpec(142, 12, RegisterType.INT32, "Target position robot joints", precision="0.01 units"),
    HoldingRegister.TARGET_POSITION_EXTERNAL_AXIS: RegisterSpec(154, 6, RegisterType.INT32, "Target position external axis", precision="0.01 units"),
    HoldingRegister.TARGET_POSITION_PLATFORM_CARTESIAN: RegisterSpec(174, 4, RegisterType.INT32, "Target position platform cartesian", precision="0.01 mm", notes="not implemented"),
    HoldingRegister.TARGET_ORIENTATION_PLATFORM_CARTESIAN: RegisterSpec(178, 2, RegisterType.INT32, "Target orientation platform cartesian", precision="0.01 °", notes="not implemented"),
    HoldingRegister.VELOCITY_FOR_MOVETO: RegisterSpec(180, 1, RegisterType.INT16, "Velocity for MoveTo", precision="0.1 % / 0.1 mm/s", notes="default 500 means 50% or 50 mm/s"),
    HoldingRegister.TARGET_VELOCITIES_EXTERNAL_AXES: RegisterSpec(181, 6, RegisterType.INT32, "Target velocities external axes in velocity mode", precision="0.1 unit/s"),
    HoldingRegister.OVERRIDE: RegisterSpec(187, 1, RegisterType.UINT16, "Override", precision="0.01 %"),
    HoldingRegister.JOG_MODE: RegisterSpec(188, 1, RegisterType.ENUM, "Jog mode", notes="Joint=0, CartBase=1, CartTool=2, Platform=3, invalid=0xffff"),

    # Program
    HoldingRegister.NAME_LOADED_ROBOT_PROGRAM: RegisterSpec(267, 32, RegisterType.STRING, "Name of loaded robot program / load robot program", notes="Up to 64 ASCII characters. Changing one or more registers triggers program load"),
    HoldingRegister.NAME_LOADED_LOGIC_PROGRAM: RegisterSpec(299, 32, RegisterType.STRING, "Name of loaded logic program / load logic program", notes="Up to 64 ASCII characters. Changing one or more registers triggers program load"),
    HoldingRegister.NUMBER_SELECTED_DIRECTORY_ENTRY: RegisterSpec(332, 1, RegisterType.UINT16, "Number of the selected directory entry", notes="0..??; if current dir is not the base dir, entry 0 is '../'"),

    # Program variables
    HoldingRegister.WRITABLE_NUMBER_VARIABLES: RegisterSpec(440, 16, RegisterType.INT16, "Writable number variables mb_num_w1..mb_num_w16", notes="1 register per variable, value rounded to nearest integer"),
    HoldingRegister.WRITABLE_POSITION_VARIABLES: RegisterSpec(456, 256, RegisterType.INT16, "Writable position variables mb_pos_w1..mb_pos_w16", precision="0.1 mm / 0.1 °", notes="16 registers per variable; see enum conversion type"),
}


class ProgramRunState(IntEnum):
    NOT_RUNNING = 0
    RUNNING = 1
    PAUSED = 2


class ReplayMode(IntEnum):
    SINGLE = 0
    REPEAT = 1
    STEP = 2
    FAST = 3


class OperationMode(IntEnum):
    STANDARD = 0
    SERIOUS_FAIL = 1
    CAN_BRIDGE = 2


class JogMode(IntEnum):
    JOINT = 0
    CART_BASE = 1
    CART_TOOL = 2
    PLATFORM = 3
    INVALID = 0xFFFF


def gsig_coil(index: int) -> int:
    """Return GSig coil address for index 0..99."""
    if not 0 <= index <= 99:
        raise ValueError("GSig coil index must be in range 0..99")
    return Coil.GSIG_START + index


def digital_output_coil(index: int) -> int:
    """Return digital output coil address for index 0..63."""
    if not 0 <= index <= 63:
        raise ValueError("Digital output coil index must be in range 0..63")
    return Coil.DOUT_START + index


def digital_input_coil(index: int) -> int:
    """Return digital input coil address for index 0..63."""
    index += 20 #Digital Inputs of the I/O-Module are offset by 21
    if not 0 <= index <= 63:
        raise ValueError("Digital input coil index must be in range 0..63")
    return Coil.DIN_START + index


def readable_number_variable_register(index: int) -> int:
    """Return input register address for readable number variable index 1..16."""
    if not 1 <= index <= 16:
        raise ValueError("Readable number variable index must be in range 1..16")
    return InputRegister.READABLE_NUMBER_VARIABLES + (index - 1)


def writable_number_variable_register(index: int) -> int:
    """Return holding register address for writable number variable index 1..16."""
    if not 1 <= index <= 16:
        raise ValueError("Writable number variable index must be in range 1..16")
    return HoldingRegister.WRITABLE_NUMBER_VARIABLES + (index - 1)


def readable_position_variable_register(index: int) -> int:
    """Return first input register address for readable position variable index 1..16."""
    if not 1 <= index <= 16:
        raise ValueError("Readable position variable index must be in range 1..16")
    return InputRegister.READABLE_POSITION_VARIABLES + ((index - 1) * 16)


def writable_position_variable_register(index: int) -> int:
    """Return first holding register address for writable position variable index 1..16."""
    if not 1 <= index <= 16:
        raise ValueError("Writable position variable index must be in range 1..16")
    return HoldingRegister.WRITABLE_POSITION_VARIABLES + ((index - 1) * 16)
