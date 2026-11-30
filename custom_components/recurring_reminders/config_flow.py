"""Configuration flow scaffold for Recurring Reminders."""

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class RecurringRemindersConfigFlow(ConfigFlow, domain=DOMAIN):
    """Prevent configuration until the integration is implemented."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Explain that setup is not yet available."""
        return self.async_abort(reason="not_implemented")
