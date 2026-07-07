"""Helpers for the FreeDNS integration."""

import asyncio
from collections.abc import Mapping
import logging
from typing import Any

from aiohttp import ClientSession

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_URL
from homeassistant.exceptions import HomeAssistantError

from .const import TIMEOUT, UPDATE_URL

_LOGGER = logging.getLogger(__name__)


async def update_freedns(
    session: ClientSession, data: Mapping[str, Any]
) -> bool:
    """Update FreeDNS."""
    url = data.get(CONF_URL) or UPDATE_URL
    auth_token = data.get(CONF_ACCESS_TOKEN)
    params = {auth_token: ""} if auth_token is not None else None

    async with asyncio.timeout(TIMEOUT):
        resp = await session.get(url, params=params)
        body = await resp.text()

    if "has not changed" in body:
        _LOGGER.debug("FreeDNS update skipped: IP has not changed")
        return True

    if "ERROR" not in body:
        _LOGGER.debug("Updating FreeDNS was successful: %s", body)
        return True

    if "Invalid update URL" in body:
        raise InvalidUpdateUrl

    _LOGGER.warning("Updating FreeDNS failed: %s", body)
    return False


class InvalidUpdateUrl(HomeAssistantError):
    """FreeDNS update URL or token is invalid."""
