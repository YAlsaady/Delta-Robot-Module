# Delta End Effector Control

Serial client for the ESP32 that drives the Delta Robot's end effector: a
suction cup on a rotation servo, or a gripper mounted instead of the suction
cup. The matching firmware is in
[`firmware/delta_endeffector/`](../firmware/delta_endeffector/).

## Serial protocol

115200 baud, one ASCII line per command:

```text
<opening> <orientation> 0 <vacuum>\n
```

| Field | Meaning |
| --- | --- |
| `opening` | Gripper servo value, mapped from 0–100 % to 90–180 |
| `orientation` | Rotation servo value, mapped from 0–180° to 150–30 |
| `0` | Reserved, always 0 |
| `vacuum` | `0` = off, `1` = on, `2` = drop |

The ESP32 does not report its state. `is_moving()` is therefore time-based:
it returns `True` for `movement_time` seconds after a servo command, and for
twice that time after a command that only changes the vacuum.

## Usage

```python
from delta_endeffector_control import EndeffectorControl

with EndeffectorControl("/dev/ttyUSB0") as ee:
    ee.rotate(110)
    ee.set_vacuum(1)  # suction on
```

Invalid values raise `EndeffectorValueError`. Commands return `False` if the
serial port is not open.
