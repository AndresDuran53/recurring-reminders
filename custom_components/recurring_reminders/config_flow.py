"""Configuration flows for Recurring Reminders."""

from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.const import CONF_DEVICE_ID, CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.selector import DeviceSelector

from .const import DOMAIN, SUBENTRY_TYPE_REMINDER

REMINDER_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_NAME): str,
        probatio.Required(CONF_DEVICE_ID): DeviceSelector(),
    }
)


@callback
def _validate_reminder(
    hass: HomeAssistant,
    user_input: dict[str, Any],
    *,
    subentry_id: str | None = None,
    previous_device_id: str | None = None,
) -> dict[str, str]:
    """Validate a Reminder's name and selected device."""
    errors = {}
    if not user_input[CONF_NAME].strip():
        errors[CONF_NAME] = "invalid_name"
    device_id = user_input[CONF_DEVICE_ID]
    device = dr.async_get(hass).async_get(device_id)
    if device is None and device_id != previous_device_id:
        errors[CONF_DEVICE_ID] = "device_not_found"
    elif device is not None and (DOMAIN, subentry_id) in device.identifiers:
        errors[CONF_DEVICE_ID] = "same_device"
    return errors


class RecurringRemindersConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the integration and its first Reminder."""

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Support independently configured Reminders."""
        return {SUBENTRY_TYPE_REMINDER: ReminderSubentryFlow}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Create the integration and its first Reminder."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate_reminder(self.hass, user_input)
            if not errors:
                return self.async_create_entry(
                    title="Recurring Reminders",
                    data={},
                    subentries=[
                        {
                            "subentry_type": SUBENTRY_TYPE_REMINDER,
                            "title": user_input[CONF_NAME].strip(),
                            "data": {CONF_DEVICE_ID: user_input[CONF_DEVICE_ID]},
                            "unique_id": None,
                        }
                    ],
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                REMINDER_SCHEMA, user_input or {}
            ),
            errors=errors,
        )


class ReminderSubentryFlow(ConfigSubentryFlow):
    """Add or reconfigure a Reminder."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Add a Reminder."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate_reminder(self.hass, user_input)
            if not errors:
                return self.async_create_entry(
                    title=user_input[CONF_NAME].strip(),
                    data={CONF_DEVICE_ID: user_input[CONF_DEVICE_ID]},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                REMINDER_SCHEMA, user_input or {}
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a Reminder without changing its identity."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate_reminder(
                self.hass,
                user_input,
                subentry_id=subentry.subentry_id,
                previous_device_id=subentry.data[CONF_DEVICE_ID],
            )
            if not errors:
                return self.async_update_and_abort(
                    self._get_entry(),
                    subentry,
                    title=user_input[CONF_NAME].strip(),
                    data_updates={CONF_DEVICE_ID: user_input[CONF_DEVICE_ID]},
                )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                REMINDER_SCHEMA,
                user_input or {CONF_NAME: subentry.title, **subentry.data},
            ),
            errors=errors,
        )
