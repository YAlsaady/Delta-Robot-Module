# Delta Robot Control

Python interface for the igus Delta Robot controller over Modbus TCP.

`DeltaRobotControl` wraps the controller's coils and registers
(`registers.py`, accessed through `modbus.py`) and provides:

- enable, disable, reset, reference and zero-torque control
- cartesian and joint moves, velocity and override velocity
- position, status and diagnostic readings
- a JSON program runner in a background thread (see the root README)
- access to an optional end effector from `delta_endeffector_control`

Creating a `DeltaRobotControl` resets and enables the controller and
references all joints, so **the robot moves on construction**.

```python
from delta_endeffector_control import EndeffectorControl
from delta_robot_control import DeltaRobotControl

robot = DeltaRobotControl("192.168.3.11", endeffector=EndeffectorControl("/dev/ttyUSB0"))
robot.connect_endeffector()
robot.move_cartesian(0.0, 0.0, 280.0, velocity=100)
print(robot.get_cartesian_position())
```

Commands that would interrupt a running program return `False` and set
`get_last_error()` while the robot is busy.

## Installation

```bash
pip install -e ../delta_endeffector_control
pip install -e .
```
