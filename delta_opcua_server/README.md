# Delta Robot OPC UA Server

Publishes `DeltaRobotControl` as an OPC UA server, by default at
`opc.tcp://0.0.0.0:4840/delta-robot/` with the namespace URI
`delta-robot-module`.

| File | Role |
| --- | --- |
| `config.py` | Configuration from `DELTA_*` environment variables |
| `nodes.py` | Address space: objects and Variables |
| `methods.py` | OPC UA Methods bound to the robot control |
| `updater.py` | Writes the robot state into the Variables every update interval |
| `server.py` | Entry point `delta-opcua-server` |

Methods run the robot calls in a worker thread and return `False` if a call
fails. The configuration, the full address space and the safety notes are in
the root README.

```bash
delta-opcua-server
```

Starting the server connects to the robot controller and references the
robot.
