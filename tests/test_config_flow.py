"""Tests for configuring Reminder devices."""

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    SOURCE_USER,
    ConfigEntryState,
)
from homeassistant.const import CONF_DEVICE_ID, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import translation
from homeassistant.helpers.selector import DeviceSelector
from pytest_homeassistant.common import MockConfigEntry

from custom_components.recurring_reminders.const import DOMAIN

SUBENTRY_TYPE = "reminder"


async def test_create_add_and_edit_reminders(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> None:
    """Create independent Reminders, then edit one without affecting the other."""
    target_entry = MockConfigEntry(domain="example")
    target_entry.add_to_hass(hass)
    target = device_registry.async_get_or_create(
        config_entry_id=target_entry.entry_id, identifiers={("example", "first")}
    )
    other_target = device_registry.async_get_or_create(
        config_entry_id=target_entry.entry_id, identifiers={("example", "second")}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert any(
        isinstance(selector, DeviceSelector)
        for selector in result["data_schema"].schema.values()
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Morning", CONF_DEVICE_ID: target.id}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    entry = result["result"]
    assert entry.state is ConfigEntryState.LOADED
    first = entry.get_subentries_of_type(SUBENTRY_TYPE)[0]
    assert first.title == "Morning"
    assert first.data == {CONF_DEVICE_ID: target.id}
    first_device = device_registry.async_get_device_by_identifier(
        (DOMAIN, first.subentry_id), entry.entry_id
    )
    assert first_device is not None
    assert first_device.name == "Morning"
    assert first_device.config_subentry_id == first.subentry_id

    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_TYPE), context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_NAME: "Evening", CONF_DEVICE_ID: target.id}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    reminders = entry.get_subentries_of_type(SUBENTRY_TYPE)
    assert len(reminders) == 2
    second = next(sub for sub in reminders if sub.subentry_id != first.subentry_id)
    second_device = device_registry.async_get_device_by_identifier(
        (DOMAIN, second.subentry_id), entry.entry_id
    )
    assert second_device is not None
    assert second_device.id != first_device.id

    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_TYPE),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": first.subentry_id},
    )
    assert result["type"] is FlowResultType.FORM
    for key, value in ((CONF_NAME, "Morning"), (CONF_DEVICE_ID, target.id)):
        assert (
            next(
                marker.description["suggested_value"]
                for marker in result["data_schema"].schema
                if marker == key
            )
            == value
        )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_NAME: "Morning", CONF_DEVICE_ID: first_device.id}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_DEVICE_ID: "same_device"}
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_NAME: "Updated", CONF_DEVICE_ID: other_target.id}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert first.title == "Updated"
    assert first.data == {CONF_DEVICE_ID: other_target.id}
    assert device_registry.async_get(first_device.id).name == "Updated"
    assert second.title == "Evening"
    assert second.data == {CONF_DEVICE_ID: target.id}

    device_registry.async_remove_device(other_target.id)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_TYPE),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": first.subentry_id},
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_NAME: "Renamed", CONF_DEVICE_ID: other_target.id}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert first.title == "Renamed"
    assert first.data == {CONF_DEVICE_ID: other_target.id}

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"

    hass.config_entries.async_remove_subentry(entry, first.subentry_id)
    await hass.async_block_till_done()
    assert device_registry.async_get(first_device.id) is None
    assert device_registry.async_get(second_device.id) is not None


async def test_invalid_device_and_name_are_reported(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> None:
    """Reject missing devices and blank Reminder names."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: " ", CONF_DEVICE_ID: "missing"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {
        CONF_NAME: "invalid_name",
        CONF_DEVICE_ID: "device_not_found",
    }
    assert not hass.config_entries.async_entries(DOMAIN)


async def test_flow_translations_are_available(hass: HomeAssistant) -> None:
    """Home Assistant can load labels and validation errors for both flows."""
    for category, keys in (
        ("config", ("step.user.data.device_id", "error.device_not_found")),
        (
            "config_subentries",
            (
                "reminder.initiate_flow.user",
                "reminder.step.reconfigure.data.device_id",
                "reminder.error.same_device",
            ),
        ),
    ):
        translations = await translation.async_get_translations(
            hass, "en", category, integrations=[DOMAIN]
        )
        for key in keys:
            assert f"component.{DOMAIN}.{category}.{key}" in translations
