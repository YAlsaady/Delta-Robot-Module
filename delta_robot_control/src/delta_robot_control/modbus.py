"""
Low-level Modbus TCP client for the igus Delta Robot.

This module wraps pyModbusTCP and provides robot-specific helper methods for:
- coils
- input registers
- holding registers
- signed / unsigned 16-bit values
- signed / unsigned 32-bit values, low-word first
- ASCII strings stored as two characters per 16-bit register

The high-level robot API should use this module instead of pyModbusTCP directly.
"""

from __future__ import annotations

import time
from threading import RLock
from typing import Iterable

from pyModbusTCP.client import ModbusClient


class ModbusError(Exception):
    """Base error for Modbus communication errors."""


class ModbusConnectionError(ModbusError):
    """Raised when the TCP connection cannot be opened."""


class ModbusReadError(ModbusError):
    """Raised when a Modbus read request fails."""


class ModbusWriteError(ModbusError):
    """Raised when a Modbus write request fails."""


class RobotModbusClient:
    """Small wrapper around pyModbusTCP.client.ModbusClient."""

    def __init__(
        self,
        host: str,
        port: int = 502,
        unit_id: int = 1,
        timeout: float = 3.0,
        auto_open: bool = True,
        auto_close: bool = False,
        retries: int = 2,
        retry_delay_s: float = 0.05,
    ) -> None:
        self._host = host
        self._port = port
        self._lock = RLock()
        self._retries = retries
        self._retry_delay_s = retry_delay_s

        self._client = ModbusClient(
            host=host,
            port=port,
            unit_id=unit_id,
            timeout=timeout,
            auto_open=auto_open,
            auto_close=auto_close,
        )

    @property
    def is_open(self) -> bool:
        with self._lock:
            return bool(self._client.is_open)

    def connect(self) -> None:
        """Open the TCP connection if it is not already open."""
        with self._lock:
            if not self._client.open():
                raise ModbusConnectionError(
                    f"Could not connect to Modbus server at {self._host}:{self._port}"
                )

    def disconnect(self) -> None:
        """Close the TCP connection."""
        with self._lock:
            self._client.close()

    def __enter__(self) -> RobotModbusClient:
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.disconnect()

    # ------------------------------------------------------------------
    # Coils
    # ------------------------------------------------------------------

    def read_coils(self, address: int, count: int = 1) -> list[bool]:
        for _ in range(self._retries + 1):
            with self._lock:
                values = self._client.read_coils(address, count)

            if values is not None:
                return values

            time.sleep(self._retry_delay_s)

        raise ModbusReadError(f"Failed to read {count} coil(s) at address {address}")

    def read_coil(self, address: int) -> bool:
        return self.read_coils(address, 1)[0]

    def write_coil(self, address: int, value: bool) -> None:
        for _ in range(self._retries + 1):
            with self._lock:
                success = self._client.write_single_coil(address, bool(value))

            if success:
                return

            time.sleep(self._retry_delay_s)

        raise ModbusWriteError(f"Failed to write coil at address {address}")

    def write_coils(self, address: int, values: Iterable[bool]) -> None:
        values_list = [bool(value) for value in values]

        for _ in range(self._retries + 1):
            with self._lock:
                success = self._client.write_multiple_coils(address, values_list)

            if success:
                return

            time.sleep(self._retry_delay_s)

        raise ModbusWriteError(
            f"Failed to write {len(values_list)} coil(s) starting at address {address}"
        )

    def pulse_coil(self, address: int) -> None:
        """
        Trigger a rising-edge command coil.

        Many robot commands in the igus mapping are edge-triggered:
        write False, then True. The controller reacts to the rising edge.

        The whole pulse is protected by one lock, so no other Modbus access
        can occur between the low and high write.
        """
        for _ in range(self._retries + 1):
            with self._lock:
                success_low = self._client.write_single_coil(address, False)
                success_high = self._client.write_single_coil(address, True)

            if success_low and success_high:
                return

            time.sleep(self._retry_delay_s)

        raise ModbusWriteError(f"Failed to pulse coil at address {address}")

    # ------------------------------------------------------------------
    # Raw register access
    # ------------------------------------------------------------------

    def read_input_registers(self, address: int, count: int = 1) -> list[int]:
        for _ in range(self._retries + 1):
            with self._lock:
                values = self._client.read_input_registers(address, count)

            if values is not None:
                return values

            time.sleep(self._retry_delay_s)

        raise ModbusReadError(
            f"Failed to read {count} input register(s) at address {address}"
        )

    def read_holding_registers(self, address: int, count: int = 1) -> list[int]:
        for _ in range(self._retries + 1):
            with self._lock:
                values = self._client.read_holding_registers(address, count)

            if values is not None:
                return values

            time.sleep(self._retry_delay_s)

        raise ModbusReadError(
            f"Failed to read {count} holding register(s) at address {address}"
        )

    def write_holding_register(self, address: int, value: int) -> None:
        register_value = self._to_uint16(value)

        for _ in range(self._retries + 1):
            with self._lock:
                success = self._client.write_single_register(address, register_value)

            if success:
                return

            time.sleep(self._retry_delay_s)

        raise ModbusWriteError(f"Failed to write holding register at address {address}")

    def write_holding_registers(self, address: int, values: Iterable[int]) -> None:
        values_list = [self._to_uint16(value) for value in values]

        for _ in range(self._retries + 1):
            with self._lock:
                success = self._client.write_multiple_registers(address, values_list)

            if success:
                return

            time.sleep(self._retry_delay_s)

        raise ModbusWriteError(
            f"Failed to write {len(values_list)} holding register(s) "
            f"starting at address {address}"
        )

    # ------------------------------------------------------------------
    # 16-bit helpers
    # ------------------------------------------------------------------

    def read_uint16_input(self, address: int) -> int:
        return self.read_input_registers(address, 1)[0]

    def read_int16_input(self, address: int) -> int:
        return self._uint16_to_int16(self.read_uint16_input(address))

    def read_uint16_holding(self, address: int) -> int:
        return self.read_holding_registers(address, 1)[0]

    def read_int16_holding(self, address: int) -> int:
        return self._uint16_to_int16(self.read_uint16_holding(address))

    def write_uint16_holding(self, address: int, value: int) -> None:
        self.write_holding_register(address, value)

    def write_int16_holding(self, address: int, value: int) -> None:
        self.write_holding_register(address, self._int16_to_uint16(value))

    def read_int16_array_input(self, address: int, count: int) -> list[int]:
        registers = self.read_input_registers(address, count)
        return [self._uint16_to_int16(value) for value in registers]

    def read_uint16_array_input(self, address: int, count: int) -> list[int]:
        return self.read_input_registers(address, count)

    # ------------------------------------------------------------------
    # 32-bit helpers
    # ------------------------------------------------------------------

    def read_uint32_input(self, address: int) -> int:
        low_word, high_word = self.read_input_registers(address, 2)
        return self._words_to_uint32(low_word, high_word)

    def read_int32_input(self, address: int) -> int:
        return self._uint32_to_int32(self.read_uint32_input(address))

    def read_uint32_holding(self, address: int) -> int:
        low_word, high_word = self.read_holding_registers(address, 2)
        return self._words_to_uint32(low_word, high_word)

    def read_int32_holding(self, address: int) -> int:
        return self._uint32_to_int32(self.read_uint32_holding(address))

    def write_uint32_holding(self, address: int, value: int) -> None:
        low_word, high_word = self._uint32_to_words(value)
        self.write_holding_registers(address, [low_word, high_word])

    def write_int32_holding(self, address: int, value: int) -> None:
        self.write_uint32_holding(address, self._int32_to_uint32(value))

    def read_int32_array_input(self, address: int, count: int) -> list[int]:
        registers = self.read_input_registers(address, count * 2)
        return [
            self._uint32_to_int32(self._words_to_uint32(registers[i], registers[i + 1]))
            for i in range(0, len(registers), 2)
        ]

    def read_int32_array_holding(self, address: int, count: int) -> list[int]:
        registers = self.read_holding_registers(address, count * 2)
        return [
            self._uint32_to_int32(self._words_to_uint32(registers[i], registers[i + 1]))
            for i in range(0, len(registers), 2)
        ]

    def write_int32_array_holding(self, address: int, values: Iterable[int]) -> None:
        registers: list[int] = []
        for value in values:
            registers.extend(self._uint32_to_words(self._int32_to_uint32(value)))
        self.write_holding_registers(address, registers)

    # ------------------------------------------------------------------
    # String helpers
    # ------------------------------------------------------------------

    def read_string_input(self, address: int, register_count: int) -> str:
        registers = self.read_input_registers(address, register_count)
        return self._registers_to_ascii(registers)

    def read_string_holding(self, address: int, register_count: int) -> str:
        registers = self.read_holding_registers(address, register_count)
        return self._registers_to_ascii(registers)

    def write_string_holding(self, address: int, register_count: int, text: str) -> None:
        registers = self._ascii_to_registers(text, register_count)
        self.write_holding_registers(address, registers)

    # ------------------------------------------------------------------
    # Conversion helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_uint16(value: int) -> int:
        if not 0 <= value <= 0xFFFF:
            raise ValueError(f"Value {value} is outside uint16 range")
        return value

    @staticmethod
    def _uint16_to_int16(value: int) -> int:
        value &= 0xFFFF
        return value - 0x10000 if value & 0x8000 else value

    @staticmethod
    def _int16_to_uint16(value: int) -> int:
        if not -0x8000 <= value <= 0x7FFF:
            raise ValueError(f"Value {value} is outside int16 range")
        return value & 0xFFFF

    @staticmethod
    def _words_to_uint32(low_word: int, high_word: int) -> int:
        """Convert two 16-bit words to uint32. igus mapping uses low word first."""
        return ((high_word & 0xFFFF) << 16) | (low_word & 0xFFFF)

    @staticmethod
    def _uint32_to_words(value: int) -> tuple[int, int]:
        if not 0 <= value <= 0xFFFFFFFF:
            raise ValueError(f"Value {value} is outside uint32 range")
        low_word = value & 0xFFFF
        high_word = (value >> 16) & 0xFFFF
        return low_word, high_word

    @staticmethod
    def _uint32_to_int32(value: int) -> int:
        value &= 0xFFFFFFFF
        return value - 0x100000000 if value & 0x80000000 else value

    @staticmethod
    def _int32_to_uint32(value: int) -> int:
        if not -0x80000000 <= value <= 0x7FFFFFFF:
            raise ValueError(f"Value {value} is outside int32 range")
        return value & 0xFFFFFFFF

    @staticmethod
    def _registers_to_ascii(registers: Iterable[int]) -> str:
        data = bytearray()
        for register in registers:
            register &= 0xFFFF
            # Two ASCII characters per register.
            # The igus mapping stores the lower byte first.
            data.append(register & 0xFF)
            data.append((register >> 8) & 0xFF)
        return data.split(b"", maxsplit=1)[0].decode("ascii", errors="ignore").strip()

    @staticmethod
    def _ascii_to_registers(text: str, register_count: int) -> list[int]:
        max_bytes = register_count * 2
        raw = text.encode("ascii", errors="ignore")[:max_bytes]
        raw = raw.ljust(max_bytes, b"")

        registers = []
        for i in range(0, max_bytes, 2):
            low_byte = raw[i]
            high_byte = raw[i + 1]
            registers.append(low_byte | (high_byte << 8))
        return registers

