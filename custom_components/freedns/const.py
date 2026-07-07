"""Constants for the FreeDNS integration."""

from datetime import timedelta

DOMAIN = "freedns"

CONF_CREDENTIAL_TYPE = "credential_type"

CREDENTIAL_TYPE_ACCESS_TOKEN = "access_token"
CREDENTIAL_TYPE_URL = "url"

DEFAULT_INTERVAL = timedelta(minutes=10)
TIMEOUT = 10
UPDATE_URL = "https://freedns.afraid.org/dynamic/update.php"
