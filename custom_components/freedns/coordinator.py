"""Coordinator for the FreeDNS integration."""

import logging
from typing import override

from aiohttp import ClientError

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_INTERVAL, DOMAIN
from .helpers import InvalidUpdateUrl, update_freedns

_LOGGER = logging.getLogger(__name__)

type FreeDnsConfigEntry = ConfigEntry[FreeDnsUpdateCoordinator]


class FreeDnsUpdateCoordinator(DataUpdateCoordinator[None]):
    """FreeDNS update coordinator."""

    config_entry: FreeDnsConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: FreeDnsConfigEntry) -> None:
        """Initialize the FreeDNS update coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=config_entry.options.get(
                CONF_SCAN_INTERVAL, DEFAULT_INTERVAL
            ),
        )
        self.session = async_get_clientsession(hass)

    @override
    async def _async_update_data(self) -> None:
        """Update FreeDNS."""
        try:
            if not await update_freedns(self.session, self.config_entry.data):
                raise UpdateFailed(
                    translation_domain=DOMAIN,
                    translation_key="update_failed",
                )
        except InvalidUpdateUrl as e:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="invalid_update_url",
            ) from e
        except (ClientError, TimeoutError) as e:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="connection_error",
            ) from e
