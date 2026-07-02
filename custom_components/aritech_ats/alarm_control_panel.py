from __future__ import annotations

from homeassistant.components.alarm_control_panel import AlarmControlPanelEntity, AlarmControlPanelEntityFeature, AlarmControlPanelState
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_ARM_AWAY_COMMAND,
    CONF_ARM_HOME_COMMAND,
    CONF_ARM_NIGHT_COMMAND,
    CONF_DISARM_CODE,
    CONF_DISARM_COMMAND,
    DATA_COORDINATOR,
    DOMAIN,
)
from .coordinator import AtsDataCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AtsDataCoordinator = hass.data[DOMAIN][entry.entry_id][DATA_COORDINATOR]
    async_add_entities([AritechAlarmEntity(entry, coordinator)])


class AritechAlarmEntity(CoordinatorEntity[AtsDataCoordinator], AlarmControlPanelEntity):
    _attr_has_entity_name = True

    def __init__(self, entry: ConfigEntry, coordinator: AtsDataCoordinator) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = entry.data[CONF_NAME]
        self._attr_unique_id = entry.entry_id
        self._attr_code_arm_required = False
        self._attr_code_format = None

    @property
    def alarm_state(self) -> str | None:
        return self.coordinator.data.state if self.coordinator.data else None

    @property
    def supported_features(self) -> AlarmControlPanelEntityFeature:
        features = AlarmControlPanelEntityFeature(0)
        options = self.coordinator.options

        if options.get(CONF_ARM_AWAY_COMMAND):
            features |= AlarmControlPanelEntityFeature.ARM_AWAY
        if options.get(CONF_ARM_HOME_COMMAND):
            features |= AlarmControlPanelEntityFeature.ARM_HOME
        if options.get(CONF_ARM_NIGHT_COMMAND):
            features |= AlarmControlPanelEntityFeature.ARM_NIGHT
        return features

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.extra_state_attributes

    async def async_alarm_disarm(self, code: str | None = None) -> None:
        command = self._entry.options.get(CONF_DISARM_COMMAND)
        if not command:
            raise ValueError("No disarm command configured")

        disarm_code = self._entry.options.get(CONF_DISARM_CODE)
        if "{code}" in command:
            if code is None and not disarm_code:
                raise ValueError("A disarm code is required by the configured command")
            command = command.format(code=code or disarm_code)

        await self.coordinator.async_send_command(
            CONF_DISARM_COMMAND,
            command_override=command,
            optimistic_state=AlarmControlPanelState.DISARMED,
        )

    async def async_alarm_arm_away(self, code: str | None = None) -> None:
        await self.coordinator.async_send_command(
            CONF_ARM_AWAY_COMMAND,
            optimistic_state=AlarmControlPanelState.ARMED_AWAY,
        )

    async def async_alarm_arm_home(self, code: str | None = None) -> None:
        await self.coordinator.async_send_command(
            CONF_ARM_HOME_COMMAND,
            optimistic_state=AlarmControlPanelState.ARMED_HOME,
        )

    async def async_alarm_arm_night(self, code: str | None = None) -> None:
        await self.coordinator.async_send_command(
            CONF_ARM_NIGHT_COMMAND,
            optimistic_state=AlarmControlPanelState.ARMED_NIGHT,
        )

    async def async_alarm_trigger(self, code: str | None = None) -> None:
        raise NotImplementedError("Trigger is not supported by the ATS panel integration")