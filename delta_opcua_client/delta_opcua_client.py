"""Synchronous OPC UA client for the order-execution interface of the Delta Robot server."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from asyncua.sync import Client


OPCUA_ENDPOINT = os.getenv("DELTA_OPCUA_URL", "opc.tcp://192.168.3.10:4840/delta-robot/")
OPCUA_NAMESPACE = os.getenv("DELTA_OPCUA_NAMESPACE", "delta-robot-module")


@dataclass
class DeltaRobotOpcUaNodes:
    execution: Any
    is_busy: Any
    prepare_card_method: Any


class DeltaRobotOpcUaClient:
    """
    Synchronous OPC UA client for the Delta Robot server.

    Provides:
    - PrepareCard(slot_num)
    - IsBusyExec subscription
    """

    def __init__(
        self,
        endpoint: str = OPCUA_ENDPOINT,
        namespace_uri: str = OPCUA_NAMESPACE,
        timeout_s: float = 10.0,
    ) -> None:
        self.endpoint = endpoint
        self.namespace_uri = namespace_uri

        self.client = Client(url=endpoint, timeout=timeout_s)
        self.namespace_index: int | None = None
        self.nodes: DeltaRobotOpcUaNodes | None = None

        self._subscription = None
        self._is_busy = False

    def connect(self) -> None:
        self.client.connect()
        self.namespace_index = self.client.get_namespace_index(self.namespace_uri)

        objects = self.client.nodes.objects
        root = objects.get_child([f"{self.namespace_index}:DeltaRobot"])
        execution = root.get_child([f"{self.namespace_index}:OrderExecution"])

        self.nodes = DeltaRobotOpcUaNodes(
            execution=execution,
            is_busy=execution.get_child([f"{self.namespace_index}:IsBusyExec"]),
            prepare_card_method=execution.get_child([f"{self.namespace_index}:PrepareCard"]),
        )

        self._is_busy = bool(self.nodes.is_busy.read_value())

    def disconnect(self) -> None:
        if self._subscription is not None:
            self._subscription.delete()
            self._subscription = None

        self.client.disconnect()

    def __enter__(self) -> DeltaRobotOpcUaClient:
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.disconnect()

    def _require_nodes(self) -> DeltaRobotOpcUaNodes:
        if self.nodes is None:
            raise RuntimeError("Client is not connected")
        return self.nodes

    def _unwrap_result(self, result) -> bool:
        if isinstance(result, (list, tuple)):
            if not result:
                return True
            return bool(result[0])
        return bool(result)

    # ------------------------------------------------------------------
    # Order execution methods
    # ------------------------------------------------------------------

    def prepare_card(self, slot_num: int) -> bool:
        """Start the pick-and-place program for the given card slot."""
        nodes = self._require_nodes()
        result = nodes.execution.call_method(
            nodes.prepare_card_method,
            int(slot_num),
        )
        return self._unwrap_result(result)

    # ------------------------------------------------------------------
    # Subscription
    # ------------------------------------------------------------------

    def subscribe_is_busy(self) -> None:
        nodes = self._require_nodes()
        self._subscription = self.client.create_subscription(200, self)
        self._subscription.subscribe_data_change(nodes.is_busy)

    def datachange_notification(self, node, value, data) -> None:
        self._is_busy = bool(value)

    def get_is_busy(self) -> bool:
        return self._is_busy
