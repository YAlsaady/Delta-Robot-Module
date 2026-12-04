# Delta End Effector Firmware

Arduino firmware for the ESP32 on the Delta Robot's end effector. It drives
the rotation servo and the suction cup's vacuum, or a gripper servo when a
gripper is mounted instead of the suction cup. The host side is the Python
package [`delta_endeffector_control`](../../delta_endeffector_control/).

## Hardware configuration

Pins are defined in [`hardware_config.h`](hardware_config.h):

| Definition | GPIO | Function |
| --- | --- | --- |
| `EE_GRIPPER_SERVO_PIN` | 26 | Gripper servo (optional) |
| `EE_ROTATION_SERVO_PIN` | 27 | Rotation servo |
| `EE_VALVE_1_PIN` | 12 | 3/2-way valve 1 |
| `EE_VALVE_2_PIN` | 14 | 3/2-way valve 2 |
| `EE_PRESSURE_PIN` | 34 | MPX5100 pressure sensor (analog) |

The valves must be switched through a suitable driver stage, never directly
from an ESP32 GPIO. GPIO 12 is a boot strapping pin of the ESP32: the valve
driver must not pull it high while the ESP32 starts.

## Build and flash

Requirements: the ESP32 Arduino core and the
[ESP32Servo](https://github.com/madhephaestus/ESP32Servo) library.

```bash
arduino-cli compile --fqbn esp32:esp32:esp32 .
arduino-cli upload  --fqbn esp32:esp32:esp32 --port /dev/ttyUSB0 .
```

Use the port of the end effector ESP32; on the deployed system prefer its
`/dev/serial/by-id/...` path.

## Serial protocol

115200 baud, one line per command:

```text
<gripper> <rotation> <reserved> <vacuum>\n
```

| Field | Range | Meaning |
| --- | --- | --- |
| `gripper` | 0–180 | Gripper servo angle |
| `rotation` | 0–180 | Rotation servo angle |
| `reserved` | — | Ignored; the host sends 0 |
| `vacuum` | 0, 1, 2 | Off, on, drop; any other value switches off |

Servo angles are clamped to 0–180. The firmware answers vacuum commands with
`On`, `Drop`, `Off` and `Off after Drop`.

## Vacuum control

- **On (1):** both valves open. A two-point control then keeps the pressure
  between 80 and 150 kPa (MPX5100 reading): below 80 kPa both valves open,
  above 150 kPa valve 2 closes at once and valve 1 after 50 ms.
- **Overload protection:** if the valves switch more than 4 times within
  2 s, the control loop is replaced by permanent suction until the next
  Off command.
- **Drop (2):** valve 1 closes and valve 2 stays open for 500 ms to release
  the part; afterwards the vacuum is off.
- **Off (0):** both valves close.

At power-up both valves are closed and both servos move to their centre
position (1500 µs pulse, 90°) until the first command arrives.
