"""Recurring Reminders integration scaffold."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reject setup until the integration is implemented."""
    raise ConfigEntryError(
        translation_domain=DOMAIN,
        translation_key="not_implemented",
    )
