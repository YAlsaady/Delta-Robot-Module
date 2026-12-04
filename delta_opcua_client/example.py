"""Pick a card from slot 1 and wait until the robot is idle again.

WARNING: this moves the physical robot. Run it only when the work area is clear.
"""

from time import sleep

from delta_opcua_client import DeltaRobotOpcUaClient

with DeltaRobotOpcUaClient() as delta:
    delta.subscribe_is_busy()

    started = delta.prepare_card(1)
    print("PrepareCard:", started)

    if started:
        sleep(0.5)

        while delta.get_is_busy():
            sleep(0.1)

        print("Finished")
