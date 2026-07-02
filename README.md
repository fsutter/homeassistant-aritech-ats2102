# AriTech ATS2102 for Home Assistant

Custom integration for Home Assistant to control an AriTech ATS2102 alarm panel over TCP/IP through an ATS1809 network module.

This project is intentionally built as a Home Assistant custom integration rather than a standalone add-on. The integration exposes an `alarm_control_panel` entity inside Home Assistant and keeps the TCP transport isolated so the ATS command set can be adapted without changing the Home Assistant layer.

## Current scope

- TCP client with reconnect-safe request/response handling
- Config flow for host, port, timeout, and panel name
- Options flow for custom arm/disarm/status commands
- `alarm_control_panel` entity with optional optimistic mode
- Optional regex-based parsing of status responses
- Debug service for sending raw commands to the panel

## Important protocol note

The ATS1809 protocol framing and commands vary depending on panel configuration and available documentation. This integration does not guess the proprietary command set. Instead, you configure the commands Home Assistant should send.

Command fields support two formats:

- Plain text: `STATUS`
- Hex bytes: `hex:02 10 31 03`

Plain text commands are encoded as UTF-8 and suffixed with the configured terminator.

## Installation

### Via HACS with a GitHub repository

1. Use the repository `https://github.com/fsutter/homeassistant-aritech-ats2102`.
2. In Home Assistant, open HACS.
3. Go to `Integrations`, open the top-right menu, then `Custom repositories`.
4. Add `https://github.com/fsutter/homeassistant-aritech-ats2102` and choose `Integration` as the category.
5. Search for `AriTech ATS2102` in HACS and install it.
6. Restart Home Assistant.
7. Add the integration from `Settings -> Devices & Services -> Add Integration`.

### Manual install

1. Copy `custom_components/aritech_ats` into your Home Assistant `config/custom_components` directory.
2. Restart Home Assistant.
3. Add the integration from `Settings -> Devices & Services -> Add Integration`.
4. Enter the ATS1809 host and port.
5. Open the integration options and configure the actual commands used by your panel.

## Example configuration approach

If your panel answers with text such as `DISARMED`, `ARMED_AWAY`, or `ALARM`, you can configure:

- `status_command`: `STATUS`
- `disarmed_regex`: `DISARMED`
- `armed_away_regex`: `ARMED_AWAY`
- `triggered_regex`: `ALARM|TRIGGERED`

If your interface uses binary frames, provide commands with the `hex:` prefix and use regex patterns only if the response contains readable text. Otherwise the integration will expose the raw response in entity attributes to help reverse-engineering.

## Debug service

Service: `aritech_ats.send_raw_command`

Fields:

- `command`: plain text or `hex:` payload
- `receive`: set to `true` to wait for a response

## Publish to GitHub

From the project root:

```bash
git init -b main
git add .
git commit -m "Initial Home Assistant ATS2102 integration"
git push -u origin main
```

## Next steps for a production deployment

- Capture the exact ATS1809 request/response frames used by your installation
- Replace the configurable command mapping with a native protocol adapter once the frame format is confirmed
- Add zone, partition, and trouble-state entities if those values are available from the panel