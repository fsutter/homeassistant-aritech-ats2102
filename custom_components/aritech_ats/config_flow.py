from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_ARM_AWAY_COMMAND,
    CONF_ARM_HOME_COMMAND,
    CONF_ARM_NIGHT_COMMAND,
    CONF_DISARM_CODE,
    CONF_DISARM_COMMAND,
    CONF_POLL_INTERVAL,
    CONF_REGEX_ARMED_AWAY,
    CONF_REGEX_ARMED_HOME,
    CONF_REGEX_ARMED_NIGHT,
    CONF_REGEX_DISARMED,
    CONF_REGEX_TRIGGERED,
    CONF_STATUS_COMMAND,
    CONF_TERMINATOR,
    CONF_TIMEOUT,
    DEFAULT_NAME,
    DEFAULT_POLL_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_TERMINATOR,
    DEFAULT_TIMEOUT,
    DOMAIN,
)


class AritechAtsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            await self.async_set_unique_id(f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                vol.Required(CONF_TIMEOUT, default=DEFAULT_TIMEOUT): vol.Coerce(float),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    def async_get_options_flow(config_entry):
        return AritechAtsOptionsFlow(config_entry)


class AritechAtsOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options = self._config_entry.options
        schema = vol.Schema(
            {
                vol.Optional(CONF_STATUS_COMMAND, default=options.get(CONF_STATUS_COMMAND, "")): str,
                vol.Optional(CONF_ARM_AWAY_COMMAND, default=options.get(CONF_ARM_AWAY_COMMAND, "")): str,
                vol.Optional(CONF_ARM_HOME_COMMAND, default=options.get(CONF_ARM_HOME_COMMAND, "")): str,
                vol.Optional(CONF_ARM_NIGHT_COMMAND, default=options.get(CONF_ARM_NIGHT_COMMAND, "")): str,
                vol.Optional(CONF_DISARM_COMMAND, default=options.get(CONF_DISARM_COMMAND, "")): str,
                vol.Optional(CONF_DISARM_CODE, default=options.get(CONF_DISARM_CODE, "")): str,
                vol.Optional(CONF_TERMINATOR, default=options.get(CONF_TERMINATOR, DEFAULT_TERMINATOR)): str,
                vol.Optional(CONF_POLL_INTERVAL, default=options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)): int,
                vol.Optional(CONF_REGEX_DISARMED, default=options.get(CONF_REGEX_DISARMED, "")): str,
                vol.Optional(CONF_REGEX_ARMED_AWAY, default=options.get(CONF_REGEX_ARMED_AWAY, "")): str,
                vol.Optional(CONF_REGEX_ARMED_HOME, default=options.get(CONF_REGEX_ARMED_HOME, "")): str,
                vol.Optional(CONF_REGEX_ARMED_NIGHT, default=options.get(CONF_REGEX_ARMED_NIGHT, "")): str,
                vol.Optional(CONF_REGEX_TRIGGERED, default=options.get(CONF_REGEX_TRIGGERED, "")): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)