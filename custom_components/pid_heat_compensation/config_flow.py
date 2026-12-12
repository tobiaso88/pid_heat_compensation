import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import selector

from .const import (
    CONF_FREEZE_CAP,
    CONF_INDOOR_SENSOR,
    CONF_OUTDOOR_SENSOR,
    DEFAULT_FREEZE_CAP,
    DEFAULT_NAME,
    DOMAIN
)

_LOGGER = logging.getLogger(__name__)

TEMP_SENSOR_SELECTOR = selector(
    {"entity": {"domain": "sensor", "device_class": "temperature"}}
)

STEP_USER_DATA_SCHEMA = vol.Schema({
    vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
    vol.Required(CONF_INDOOR_SENSOR): TEMP_SENSOR_SELECTOR,
    vol.Required(CONF_OUTDOOR_SENSOR): TEMP_SENSOR_SELECTOR,
})

class PIDHeatCompensationConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            title = user_input.get(CONF_NAME, DEFAULT_NAME)
            return self.async_create_entry(title=title, data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors={},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PIDHeatCompensationOptionsFlow()


class PIDHeatCompensationOptionsFlow(config_entries.OptionsFlow):
    """Options that change controller behavior after setup."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        # Options override the sensors chosen at setup (climate merges data + options),
        # so a sensor can be replaced or renamed without re-adding the integration.
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(
                    CONF_INDOOR_SENSOR, default=current[CONF_INDOOR_SENSOR]
                ): TEMP_SENSOR_SELECTOR,
                vol.Required(
                    CONF_OUTDOOR_SENSOR, default=current[CONF_OUTDOOR_SENSOR]
                ): TEMP_SENSOR_SELECTOR,
                vol.Required(
                    CONF_FREEZE_CAP,
                    default=current.get(CONF_FREEZE_CAP, DEFAULT_FREEZE_CAP),
                ): bool,
            }),
        )
