"""Config flow for the FreeDNS integration."""

from collections.abc import Mapping
import logging
from typing import Any, override

from aiohttp import ClientError
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_SCAN_INTERVAL, CONF_URL
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_CREDENTIAL_TYPE,
    CREDENTIAL_TYPE_ACCESS_TOKEN,
    CREDENTIAL_TYPE_URL,
    DEFAULT_INTERVAL,
    DOMAIN,
)
from .helpers import InvalidUpdateUrl, update_freedns
from .issue import deprecate_yaml_issue

_LOGGER = logging.getLogger(__name__)

CREDENTIAL_TYPE_SCHEMA = vol.Schema(
    {
        vol.Required(
            CONF_CREDENTIAL_TYPE, default=CREDENTIAL_TYPE_ACCESS_TOKEN
        ): SelectSelector(
            SelectSelectorConfig(
                options=[CREDENTIAL_TYPE_ACCESS_TOKEN, CREDENTIAL_TYPE_URL],
                translation_key=CONF_CREDENTIAL_TYPE,
                mode=SelectSelectorMode.DROPDOWN,
            )
        )
    }
)

SECRET_SELECTOR = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password")
)


class FreeDnsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for FreeDNS."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the FreeDNS config flow."""
        self._credential_type: str | None = None

    @staticmethod
    @override
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return FreeDnsOptionsFlowHandler()

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step."""
        if user_input is not None:
            self._credential_type = user_input[CONF_CREDENTIAL_TYPE]
            return await self.async_step_credentials()

        return self.async_show_form(
            step_id="user",
            data_schema=CREDENTIAL_TYPE_SCHEMA,
            errors={},
        )

    async def async_step_credentials(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the credentials step."""
        if self._credential_type is None:
            return await self.async_step_user()

        errors: dict[str, str] = {}
        credential_key = (
            CONF_ACCESS_TOKEN
            if self._credential_type == CREDENTIAL_TYPE_ACCESS_TOKEN
            else CONF_URL
        )

        if user_input is not None:
            data = {credential_key: user_input[credential_key]}
            errors = await self._async_validate(data)
            if not errors:
                return self.async_create_entry(title="FreeDNS", data=data)

        return self.async_show_form(
            step_id="credentials",
            data_schema=vol.Schema({vol.Required(credential_key): SECRET_SELECTOR}),
            errors=errors,
        )

    async def async_step_import(
        self, import_info: dict[str, Any]
    ) -> config_entries.ConfigFlowResult:
        """Import config from YAML."""
        data = {
            key: import_info[key]
            for key in (CONF_ACCESS_TOKEN, CONF_URL)
            if key in import_info
        }
        errors = await self._async_validate(data)
        if errors:
            deprecate_yaml_issue(self.hass, import_success=False)
            return self.async_abort(reason=errors["base"])

        options = {}
        if CONF_SCAN_INTERVAL in import_info:
            options[CONF_SCAN_INTERVAL] = import_info[CONF_SCAN_INTERVAL]

        deprecate_yaml_issue(self.hass, import_success=True)
        return self.async_create_entry(title="FreeDNS", data=data, options=options)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle reconfigure flow."""
        entry = self._get_reconfigure_entry()
        current_credential_type = (
            CREDENTIAL_TYPE_ACCESS_TOKEN
            if CONF_ACCESS_TOKEN in entry.data
            else CREDENTIAL_TYPE_URL
        )

        if user_input is not None:
            self._credential_type = user_input[CONF_CREDENTIAL_TYPE]
            return await self.async_step_reconfigure_credentials()

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                data_schema=CREDENTIAL_TYPE_SCHEMA,
                suggested_values={CONF_CREDENTIAL_TYPE: current_credential_type},
            ),
            errors={},
        )

    async def async_step_reconfigure_credentials(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle credentials during reconfigure."""
        if self._credential_type is None:
            return await self.async_step_reconfigure()

        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()
        credential_key = (
            CONF_ACCESS_TOKEN
            if self._credential_type == CREDENTIAL_TYPE_ACCESS_TOKEN
            else CONF_URL
        )

        if user_input is not None:
            data = {credential_key: user_input[credential_key]}
            errors = await self._async_validate(data)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)

        return self.async_show_form(
            step_id="reconfigure_credentials",
            data_schema=vol.Schema({vol.Required(credential_key): SECRET_SELECTOR}),
            errors=errors,
        )

    async def _async_validate(self, data: dict[str, str]) -> dict[str, str]:
        """Validate FreeDNS credentials."""
        try:
            if not await update_freedns(async_get_clientsession(self.hass), data):
                return {"base": "update_failed"}
        except InvalidUpdateUrl:
            return {"base": "invalid_update_url"}
        except ClientError:
            return {"base": "cannot_connect"}
        except TimeoutError:
            return {"base": "timeout"}
        except Exception:
            _LOGGER.exception("Unexpected exception")
            return {"base": "unknown"}

        return {}


class FreeDnsOptionsFlowHandler(config_entries.OptionsFlowWithReload):
    """Handle FreeDNS options."""

    async def async_step_init(
        self, user_input: Mapping[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage FreeDNS options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=dict(user_input))

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL,
                        default=self.config_entry.options.get(
                            CONF_SCAN_INTERVAL, DEFAULT_INTERVAL
                        ),
                    ): vol.All(cv.time_period, cv.positive_timedelta)
                }
            ),
        )
