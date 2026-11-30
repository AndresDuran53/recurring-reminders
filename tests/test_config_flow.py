"""Tests for the incomplete configuration flow."""

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.recurring_reminders.const import DOMAIN


async def test_user_flow_aborts_until_implemented(hass: HomeAssistant) -> None:
    """A user cannot create a nonfunctional config entry."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "not_implemented"
    assert not hass.config_entries.async_entries(DOMAIN)
