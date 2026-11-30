"""Tests for integration setup."""

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.recurring_reminders.const import DOMAIN


async def test_config_entry_setup_fails_until_implemented(hass: HomeAssistant) -> None:
    """An existing entry must not appear to set up successfully."""
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)

    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
