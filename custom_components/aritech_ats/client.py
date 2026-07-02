from __future__ import annotations

import asyncio
import logging
from typing import Final

from .const import DEFAULT_TERMINATOR

LOGGER: Final = logging.getLogger(__name__)


def parse_command(command: str, terminator: str = DEFAULT_TERMINATOR) -> bytes:
    if command.startswith("hex:"):
        payload = command[4:].strip()
        normalized = " ".join(payload.split())
        return bytes.fromhex(normalized)

    return f"{command}{terminator}".encode("utf-8")


class AtsTcpClient:
    def __init__(self, host: str, port: int, timeout: float) -> None:
        self._host = host
        self._port = port
        self._timeout = timeout
        self._lock = asyncio.Lock()

    async def send(self, command: str, *, expect_response: bool, terminator: str) -> bytes:
        payload = parse_command(command, terminator)

        async with self._lock:
            LOGGER.debug("Sending %s bytes to ATS panel at %s:%s", len(payload), self._host, self._port)
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port),
                timeout=self._timeout,
            )
            try:
                writer.write(payload)
                await asyncio.wait_for(writer.drain(), timeout=self._timeout)

                if not expect_response:
                    return b""

                response = await asyncio.wait_for(reader.read(4096), timeout=self._timeout)
                LOGGER.debug("Received %s bytes from ATS panel", len(response))
                return response
            finally:
                writer.close()
                await writer.wait_closed()

    async def probe(self) -> None:
        async with self._lock:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port),
                timeout=self._timeout,
            )
            writer.close()
            await writer.wait_closed()