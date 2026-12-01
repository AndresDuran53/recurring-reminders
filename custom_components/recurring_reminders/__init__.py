"""Recurring Reminders integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, SUBENTRY_TYPE_REMINDER


async def _async_update_devices(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Register devices for the current Reminder subentries."""
    registry = dr.async_get(hass)
    for subentry in entry.get_subentries_of_type(SUBENTRY_TYPE_REMINDER):
        registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            config_subentry_id=subentry.subentry_id,
            identifiers={(DOMAIN, subentry.subentry_id)},
            name=subentry.title,
            entry_type=dr.DeviceEntryType.SERVICE,
        )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Register Reminder devices and keep them in sync with their subentries."""
    await _async_update_devices(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_devices))


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Unload the entry; Home Assistant removes the registered listener."""
