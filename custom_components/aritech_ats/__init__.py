from __future__ import annotations

import logging
from typing import Final

import voluptuous as vol

from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.typing import ConfigType

from .client import AtsTcpClient
from .const import (
    CONF_TERMINATOR,
    CONF_TIMEOUT,
    DATA_CLIENT,
    DATA_COORDINATOR,
    DOMAIN,
    PLATFORMS,
    SERVICE_SEND_RAW_COMMAND,
)
from .coordinator import AtsDataCoordinator

LOGGER: Final = logging.getLogger(__name__)

SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required("command"): str,
        vol.Optional("receive", default=False): bool,
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry) -> bool:
    client = AtsTcpClient(
        host=entry.data[CONF_HOST],
        port=entry.data[CONF_PORT],
        timeout=entry.data[CONF_TIMEOUT],
    )

    coordinator = AtsDataCoordinator(
        hass,
        client,
        entry.title or entry.data[CONF_NAME],
        {**entry.data, **entry.options},
    )

    await client.probe()

    hass.data[DOMAIN][entry.entry_id] = {
        DATA_CLIENT: client,
        DATA_COORDINATOR: coordinator,
    }

    if coordinator.options.get("status_command"):
        await coordinator.async_config_entry_first_refresh()

    if not hass.services.has_service(DOMAIN, SERVICE_SEND_RAW_COMMAND):

        async def _handle_send_raw(call: ServiceCall) -> None:
            command = call.data["command"]
            expect_response = call.data["receive"]
            for item in hass.data[DOMAIN].values():
                service_coordinator: AtsDataCoordinator = item[DATA_COORDINATOR]
                await service_coordinator.async_send_command(
                    "service_override",
                    expect_response=expect_response,
                    command_override=command,
                )

        hass.services.async_register(
            DOMAIN,
            SERVICE_SEND_RAW_COMMAND,
            _handle_send_raw,
            schema=SERVICE_SCHEMA,
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)

    if not hass.data[DOMAIN] and hass.services.has_service(DOMAIN, SERVICE_SEND_RAW_COMMAND):
        hass.services.async_remove(DOMAIN, SERVICE_SEND_RAW_COMMAND)

    return unload_ok