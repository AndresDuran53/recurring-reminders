"""Tests for Reminder integration lifecycle."""

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant.common import MockConfigEntry

from custom_components.recurring_reminders.const import DOMAIN


async def test_setup_reload_and_removal(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> None:
    """Stored Reminders retain their registry identities across reloads."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        subentries_data=[
            {
                "subentry_type": "reminder",
                "title": "Example",
                "data": {CONF_DEVICE_ID: "missing"},
                "unique_id": None,
            }
        ],
    )
    entry.add_to_hass(hass)
    subentry = entry.get_subentries_of_type("reminder")[0]

    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, subentry.subentry_id), entry.entry_id
    )
    assert device is not None

    assert await hass.config_entries.async_reload(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    assert device_registry.async_get(device.id) is not None
    assert await hass.config_entries.async_remove(entry.entry_id)
    assert device_registry.async_get(device.id) is None
