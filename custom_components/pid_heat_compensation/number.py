import math
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.restore_state import RestoreEntity
from .const import DOMAIN

async def async_setup_entry(hass, config_entry, async_add_entities):
    """Set up the PID parameter numbers."""
    # Vi skapar en lista med de parametrar vi vill kunna styra
    entities = [
        PIDParameterNumber(config_entry, "Kp", -2.0, -10.0, 10.0),
        PIDParameterNumber(config_entry, "Ki", 0.0, -5.0, 5.0, step=0.0001),
        PIDParameterNumber(config_entry, "Kd", 0.0, -5.0, 5.0, step=0.001),
        PIDParameterNumber(config_entry, "Weather Factor", 1.0, 0.0, 2.0),
    ]
    async_add_entities(entities)

class PIDParameterNumber(NumberEntity, RestoreEntity):
    """En entitet som ersätter input_number för PID-inställningar."""

    def __init__(self, config_entry, name, initial_value, min_val, max_val, step=0.01):
        self._config_entry = config_entry
        self._config_entry_id = config_entry.entry_id
        self._attr_name = f"{config_entry.title} {name}"
        self._attr_unique_id = f"{config_entry.entry_id}_{name.lower().replace(' ', '_')}"
        self._attr_native_value = initial_value
        self._attr_native_min_value = min_val
        self._attr_native_max_value = max_val
        # Ki needs finer resolution: simple-pid integrates per second.
        self._attr_native_step = step
        self._attr_mode = NumberMode.BOX  # Gör att man kan skriva in värdet exakt

        # Vi kategoriserar dessa som 'config' så de inte skräpar ner vanliga vyer
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_icon = "mdi:tune"

    @property
    def device_info(self):
        """Kopplar entiteten till en gemensam enhet."""
        return {
            "identifiers": {(DOMAIN, self._config_entry_id)},
            "name": self._config_entry.title,
            "manufacturer": "tobiaso88",
            "model": "PID Heat Compensation",
        }

    async def async_set_native_value(self, value: float) -> None:
        """Uppdatera värdet när användaren ändrar i UI."""
        if not math.isfinite(value) or not self._attr_native_min_value <= value <= self._attr_native_max_value:
            raise ValueError("PID parameter must be finite and within its limits")
        self._attr_native_value = value
        self.async_write_ha_state()
        # Här kan du också trigga en omräkning i din PID-controller direkt!

    async def async_added_to_hass(self) -> None:
        """Återställ senast sparat värde efter omstart."""
        await super().async_added_to_hass()

        last_state = await self.async_get_last_state()
        if not last_state or last_state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN, None):
            return

        try:
            value = float(last_state.state)
            if math.isfinite(value) and self._attr_native_min_value <= value <= self._attr_native_max_value:
                self._attr_native_value = value
        except (TypeError, ValueError):
            return
