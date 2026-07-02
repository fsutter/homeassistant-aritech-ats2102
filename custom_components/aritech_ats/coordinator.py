from __future__ import annotations

from dataclasses import dataclass
import logging
import re
from typing import Final

from homeassistant.components.alarm_control_panel import AlarmControlPanelState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import AtsTcpClient
from .const import (
    ATTR_LAST_COMMAND,
    ATTR_LAST_ERROR,
    ATTR_RAW_RESPONSE,
    CONF_ARM_AWAY_COMMAND,
    CONF_ARM_HOME_COMMAND,
    CONF_ARM_NIGHT_COMMAND,
    CONF_DISARM_COMMAND,
    CONF_POLL_INTERVAL,
    CONF_REGEX_ARMED_AWAY,
    CONF_REGEX_ARMED_HOME,
    CONF_REGEX_ARMED_NIGHT,
    CONF_REGEX_DISARMED,
    CONF_REGEX_TRIGGERED,
    CONF_STATUS_COMMAND,
    CONF_TERMINATOR,
    DEFAULT_POLL_INTERVAL,
)

LOGGER: Final = logging.getLogger(__name__)


@dataclass(slots=True)
class AtsStatus:
    state: str | None
    raw_response: str | None
    last_command: str | None
    last_error: str | None


class AtsDataCoordinator(DataUpdateCoordinator[AtsStatus]):
    def __init__(self, hass: HomeAssistant, client: AtsTcpClient, title: str, options: dict) -> None:
        self._client = client
        self._options = options
        self._terminator = options.get(CONF_TERMINATOR, "\r\n")
        self._last_status = AtsStatus(state=None, raw_response=None, last_command=None, last_error=None)
        interval = int(options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL))
        super().__init__(
            hass,
            LOGGER,
            name=title,
            update_interval=None if not options.get(CONF_STATUS_COMMAND) else __import__("datetime").timedelta(seconds=interval),
        )

    @property
    def options(self) -> dict:
        return self._options

    @property
    def terminator(self) -> str:
        return self._terminator

    async def _async_update_data(self) -> AtsStatus:
        status_command = self._options.get(CONF_STATUS_COMMAND)
        if not status_command:
            return self._last_status

        try:
            response = await self._client.send(
                status_command,
                expect_response=True,
                terminator=self._terminator,
            )
        except Exception as err:
            self._last_status = AtsStatus(
                state=self._last_status.state,
                raw_response=self._last_status.raw_response,
                last_command=status_command,
                last_error=str(err),
            )
            raise UpdateFailed(str(err)) from err

        decoded = response.decode("utf-8", errors="replace").strip()
        state = self._map_state(decoded)
        self._last_status = AtsStatus(
            state=state,
            raw_response=decoded,
            last_command=status_command,
            last_error=None,
        )
        return self._last_status

    async def async_send_command(
        self,
        option_key: str,
        *,
        expect_response: bool = False,
        optimistic_state: str | None = None,
        command_override: str | None = None,
    ) -> bytes:
        command = command_override or self._options.get(option_key)
        if not command:
            raise ValueError(f"Missing configured command for {option_key}")

        response = await self._client.send(
            command,
            expect_response=expect_response,
            terminator=self._terminator,
        )
        decoded = response.decode("utf-8", errors="replace").strip() if response else self._last_status.raw_response

        new_state = self._map_state(decoded) if decoded else optimistic_state
        self._last_status = AtsStatus(
            state=new_state or self._last_status.state,
            raw_response=decoded,
            last_command=command,
            last_error=None,
        )
        self.async_set_updated_data(self._last_status)
        return response

    def _map_state(self, response: str | None) -> str | None:
        if not response:
            return None

        regex_map = (
            (CONF_REGEX_TRIGGERED, AlarmControlPanelState.TRIGGERED),
            (CONF_REGEX_DISARMED, AlarmControlPanelState.DISARMED),
            (CONF_REGEX_ARMED_AWAY, AlarmControlPanelState.ARMED_AWAY),
            (CONF_REGEX_ARMED_HOME, AlarmControlPanelState.ARMED_HOME),
            (CONF_REGEX_ARMED_NIGHT, AlarmControlPanelState.ARMED_NIGHT),
        )
        for option_key, state in regex_map:
            pattern = self._options.get(option_key)
            if pattern and re.search(pattern, response, flags=re.IGNORECASE):
                return state

        normalized = response.lower()
        if "disarm" in normalized:
            return AlarmControlPanelState.DISARMED
        if "armed_away" in normalized or "arm away" in normalized:
            return AlarmControlPanelState.ARMED_AWAY
        if "armed_home" in normalized or "stay" in normalized or "arm home" in normalized:
            return AlarmControlPanelState.ARMED_HOME
        if "night" in normalized:
            return AlarmControlPanelState.ARMED_NIGHT
        if "alarm" in normalized or "trigger" in normalized:
            return AlarmControlPanelState.TRIGGERED
        return None

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        return {
            ATTR_RAW_RESPONSE: self._last_status.raw_response,
            ATTR_LAST_COMMAND: self._last_status.last_command,
            ATTR_LAST_ERROR: self._last_status.last_error,
        }