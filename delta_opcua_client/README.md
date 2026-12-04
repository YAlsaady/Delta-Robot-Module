# Delta Robot OPC UA Client

Synchronous client for the order-execution interface of the Delta Robot
server. It calls `PrepareCard` and follows `IsBusyExec` through a
subscription.

| Variable | Default |
| --- | --- |
| `DELTA_OPCUA_URL` | `opc.tcp://192.168.3.10:4840/delta-robot/` |
| `DELTA_OPCUA_NAMESPACE` | `delta-robot-module` |

The client needs `asyncua`. Run the example from this directory:

```bash
python example.py
```

**The example moves the robot**: it picks a card from slot 1. Make sure the
work area is clear first.
