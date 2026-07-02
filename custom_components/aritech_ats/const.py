from __future__ import annotations

DOMAIN = "aritech_ats"
PLATFORMS = ["alarm_control_panel"]

DEFAULT_NAME = "AriTech ATS2102"
DEFAULT_PORT = 3001
DEFAULT_TIMEOUT = 5.0
DEFAULT_POLL_INTERVAL = 30
DEFAULT_TERMINATOR = "\\r\\n"

CONF_ARM_AWAY_COMMAND = "arm_away_command"
CONF_ARM_HOME_COMMAND = "arm_home_command"
CONF_ARM_NIGHT_COMMAND = "arm_night_command"
CONF_DISARM_COMMAND = "disarm_command"
CONF_DISARM_CODE = "disarm_code"
CONF_HOST = "host"
CONF_NAME = "name"
CONF_POLL_INTERVAL = "poll_interval"
CONF_PORT = "port"
CONF_STATUS_COMMAND = "status_command"
CONF_TERMINATOR = "terminator"
CONF_TIMEOUT = "timeout"

CONF_REGEX_ARMED_AWAY = "armed_away_regex"
CONF_REGEX_ARMED_HOME = "armed_home_regex"
CONF_REGEX_ARMED_NIGHT = "armed_night_regex"
CONF_REGEX_DISARMED = "disarmed_regex"
CONF_REGEX_TRIGGERED = "triggered_regex"

DATA_CLIENT = "client"
DATA_COORDINATOR = "coordinator"

ATTR_RAW_RESPONSE = "raw_response"
ATTR_LAST_COMMAND = "last_command"
ATTR_LAST_ERROR = "last_error"

SERVICE_SEND_RAW_COMMAND = "send_raw_command"