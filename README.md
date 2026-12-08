# Delta Robot Module

Control software for the igus Delta Robot of the **Digital Factory** at the
University of Applied Sciences Emden/Leer, a modular Industry 4.0 research and
teaching demonstrator.

The robot picks business cards from a card holder with a suction cup and
places them at a target position. The robot controller is driven over
Modbus TCP, and the end effector by an ESP32 over USB serial. Both are exposed
through one OPC UA server, through which the Order Execution System (OES) and
the Asset Administration Shell (AAS) integration use the module.

## Features

- **OPC UA server** with status, position, motion, program, diagnostics,
  end effector and order-execution nodes
- **Card handling:** `PrepareCard(slot)` runs a stored pick-and-place program
  for the given card slot
- **JSON robot programs** with linear moves, sensor-guided search, transport
  monitoring and sub-program calls
- **End effector:** suction cup (off, on, drop) with a rotation servo; a
  gripper can be mounted instead
- **Diagnostics:** supply voltage, current, work load and joint temperatures
- **Configuration** through environment variables

## Architecture

```text
         OES / AAS–OPC UA bridge / OPC UA clients
                        │  OPC UA (opc.tcp://<host>:4840/delta-robot/)
                        ▼
              ┌──────────────────────┐
              │  delta_opcua_server  │  address space, methods, state updater
              └──────────┬───────────┘
                         ▼
              ┌──────────────────────┐
              │ delta_robot_control  │  robot state, motion, program runner
              └─────┬──────────┬─────┘
          Modbus TCP│          │
                    ▼          ▼
          igus robot      delta_endeffector_control
          controller               │ USB serial
                                   ▼
                       ESP32: rotation servo, vacuum,
                       optional gripper servo
```

## Repository layout

| Path | Contents |
| --- | --- |
| [`delta_endeffector_control/`](delta_endeffector_control/) | Serial client for the end effector ESP32 |
| [`delta_robot_control/`](delta_robot_control/) | Modbus TCP robot control and JSON program runner |
| [`delta_opcua_server/`](delta_opcua_server/) | OPC UA server (`delta-opcua-server`) |
| [`delta_opcua_client/`](delta_opcua_client/) | OPC UA client for order execution, with example |
| [`firmware/delta_endeffector/`](firmware/delta_endeffector/) | ESP32 Arduino firmware of the end effector |
| [`programs/`](programs/) | Pick-and-place programs, one per card slot |
| [`systemd/`](systemd/) | systemd unit template for the server |

## Hardware

| Component | Connection | Default |
| --- | --- | --- |
| igus Delta Robot controller | Modbus TCP | `192.168.3.11:502`, unit 1 |
| End effector ESP32 ([firmware](firmware/delta_endeffector/)) | USB serial, 115200 baud | `/dev/ttyUSB0` |
| Card sensor | Digital input 1 of the robot controller | — |

The end effector carries a suction cup on a rotation servo. Two 3/2-way
valves and an MPX5100 pressure sensor keep the vacuum in a two-point control.
A gripper servo can be mounted instead of the suction cup; the software
supports both.

## Installation

Python 3.10 or later is required. Install the packages into one virtual
environment in dependency order:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ./delta_endeffector_control
pip install -e ./delta_robot_control
pip install -e ./delta_opcua_server
```

The server pins `asyncua==1.2b2`. Do not share this environment with modules
that need a different `asyncua` version.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `DELTA_ROBOT_HOST` | `192.168.3.11` | IP address of the robot controller |
| `DELTA_ROBOT_PORT` | `502` | Modbus TCP port |
| `DELTA_ROBOT_UNIT_ID` | `1` | Modbus unit ID |
| `DELTA_ROBOT_TIMEOUT_S` | `5.0` | Modbus timeout |
| `DELTA_EE_ENABLED` | `true` | Use the end effector |
| `DELTA_EE_PORT` | `/dev/ttyUSB0` | Serial port of the end effector ESP32 |
| `DELTA_EE_BAUDRATE` | `115200` | Serial baud rate |
| `DELTA_EE_TIMEOUT_S` | `1.0` | Serial timeout |
| `DELTA_EE_MOVEMENT_TIME_S` | `1.0` | Time the end effector is reported as moving after a command |
| `DELTA_OPCUA_ENDPOINT` | `opc.tcp://0.0.0.0:4840/delta-robot/` | OPC UA endpoint |
| `DELTA_OPCUA_SERVER_NAME` | `Delta Robot OPC UA Server` | Server name |
| `DELTA_OPCUA_NAMESPACE` | `delta-robot-module` | Namespace URI |
| `DELTA_UPDATE_INTERVAL_S` | `0.5` | Interval for publishing the robot state |
| `DELTA_PROGRAM_DIR` | `programs/` | Directory of the `slot<N>.json` programs |

Use a stable `/dev/serial/by-id/...` path for `DELTA_EE_PORT` on the deployed
system.

## Usage

```bash
export DELTA_EE_PORT=/dev/serial/by-id/<esp32-device>
delta-opcua-server
```

**The robot moves when the server starts.** Creating the robot control resets
and enables the controller and runs a reference move of all joints. Make sure
the work area is clear before starting the server.

There is no simulation mode; the server needs the robot controller and,
unless `DELTA_EE_ENABLED=false`, the end effector.

The [client example](delta_opcua_client/example.py) picks a card from slot 1
and waits until the robot is idle again.

## Autostart

[`systemd/delta-opcua-server.service`](systemd/delta-opcua-server.service)
is a unit template that starts `delta-opcua-server` at boot. It reads its
configuration from `.env` in the module directory (one `NAME=value` per line,
see [Configuration](#configuration)); set at least `DELTA_EE_PORT` there. The
service user must be allowed to open the serial port (`dialout`).

**With the service enabled, the robot runs its reference move whenever the
module computer boots.** Enable it only if the work area is guaranteed to be
clear at that time. The service is never restarted automatically: after a
failure, check the work area and start it by hand.

Run the commands from the module directory as the user that owns the virtual
environment. They replace the placeholders in the templates and install them
into `/etc/systemd/system/`:

```bash
for unit in systemd/*.service; do
    sed -e "s|@USER@|$USER|g" -e "s|@HOME@|$HOME|g" -e "s|@MODULE_DIR@|$PWD|g" "$unit" \
        | sudo tee "/etc/systemd/system/$(basename "$unit")" > /dev/null
done
sudo systemctl daemon-reload
sudo systemctl enable --now delta-opcua-server.service
```

```bash
systemctl status delta-opcua-server
journalctl -u delta-opcua-server -f
sudo systemctl stop delta-opcua-server
```

Stopping the service sends `SIGINT`, which closes the robot connection.

## OPC UA interface

All nodes are below the object `DeltaRobot` in the namespace
`delta-robot-module`. NodeIds are strings, for example `ns=2;s=IsBusy`;
clients should resolve the namespace URI instead of assuming index 2.

| Object | Variables | Methods |
| --- | --- | --- |
| `Status` | `IsConnected`, `IsEnabled`, `IsReferenced`, `IsMoving`, `IsBusy`, `IsProgramRunning`, `IsStopRequested`, `IsZeroTorque`, `IsOperatingOkay`, `HasError`, `LastError` | — |
| `Position` | `X`, `Y`, `Z` (mm) | — |
| `Motion` | `Velocity`, `OverrideVelocity` | `MoveCartesian`, `MoveAxial`, `StopMotion`, `SetVelocity`, `SetOverrideVelocity` |
| `Program` | `CurrentProgramName`, `CurrentProgramStep`, `ProgramStepCount`, `ProgramProgress` | `RunProgramFile`, `StopProgram` |
| `Control` | — | `Enable`, `Disable`, `Reset`, `ReferenceAll`, `SetZeroTorque` |
| `Diagnostics` | `Voltage`, `CurrentTotal`, `WorkLoad`, `UptimeMotion`, `JointElectronicsTemperature1..3`, `JointMotorTemperature1..3` | — |
| `Endeffector` | `HasEndeffector`, `IsEndeffectorConnected`, `IsEndeffectorMoving`, `Opening`, `Orientation`, `Vacuum` | `ConnectEndeffector`, `DisconnectEndeffector`, `OpenEndeffector`, `CloseEndeffector`, `RotateEndeffector`, `SetVacuum`, `ControlEndeffector` |
| `OrderExecution` | `IsBusyExec` | `PrepareCard` |

Vacuum commands are `0` (off), `1` (on), and `2` (drop). `OpenEndeffector`,
`CloseEndeffector` and `Opening` only apply when a gripper is mounted.

`PrepareCard(slot)` runs `slot<N>.json` from `DELTA_PROGRAM_DIR` in the
background and returns `True` once the program has started. Track completion
through `IsBusy` / `IsBusyExec` and `HasError`; the Order Execution System
relies on these Variables.

## Robot programs

A program is a JSON file with a list of steps. Each step has a `function`, its
`args`, and an optional end effector command that is applied before the move:

```json
{
  "program": [
    {"step": "1", "function": "lin",  "args": [[57.99, -194.09, 245.5], 100],
     "endeffector": "suction", "endeff_args": [0, 110]},
    {"step": "2", "function": "srch", "args": [[57.99, -194.09, 245.5], [57.99, -194.09, 191.5]],
     "endeffector": "suction", "endeff_args": [1, 110]},
    {"step": "3", "function": "lin",  "args": [[-360.02, -49.59, 243.51], 100, "transport"],
     "endeffector": "suction", "endeff_args": [1, 110]}
  ]
}
```

| Function | Arguments | Behaviour |
| --- | --- | --- |
| `lin` | `[[x, y, z], velocity]` | Linear move to the position (mm) |
| `lin` | `[[x, y, z], velocity, "transport"]` | Move while digital input 1 (card held) is active; if it drops, stop and wait until it is active again, then continue; fails if a move takes longer than 10 s |
| `lin` | `[[x, y, z], velocity, "drop"]` | Wait until digital input 1 is inactive (card released), then move |
| `srch` | `[[start], [end], distance?]` | Move from start towards end until digital input 1 detects the card, move `distance` mm further at low speed, then return to start; fails if no card is found within 10 s |
| `call` | `"other.json"` | Insert the steps of another program (path relative to the calling file) |

End effector commands: `"suction"` with `[vacuum, orientation]` or
`"gripper"` with `[opening_percent, orientation]`. Orientation is in degrees
(0 to 180).

Before the first step, the runner resets and enables the robot and references
it if needed. `StopProgram` stops the program and the current motion.

## Safety

The Delta Robot is a moving machine. Before any live operation:

- the work area must be clear of people and objects
- the emergency stop must be reachable and working
- the robot controller and end effector must be the intended devices

Starting the server, `PrepareCard`, `RunProgramFile`, `ReferenceAll` and every
`Move*` method move the robot. The vacuum and the card sensor are part of
safe card handling; do not bypass them.

The OPC UA endpoint uses no security policy and is meant for the isolated
laboratory network. Do not expose it to an untrusted network without OPC UA
certificates, authentication and a suitable security policy.

## License

[MIT](LICENSE)
