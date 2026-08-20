"""Tests for the StepUpdatePolling flow logic."""

from custom_components.idf_mobilite_assistant.const import CONF_BACKGROUND_POLLING
from custom_components.idf_mobilite_assistant.steps.update_polling import StepUpdatePolling
import pytest


@pytest.mark.asyncio
async def test_update_polling_shows_form(flow_factory):
    """With no input, the step must show the toggle form."""
    step = flow_factory(StepUpdatePolling)
    step.entry = type("obj", (), {"data": {CONF_BACKGROUND_POLLING: True}})()

    result = await step.async_step_update_polling()

    assert result["step_id"] == "update_polling"


@pytest.mark.asyncio
async def test_update_polling_updates_entry_and_returns_to_menu(flow_factory):
    """Submitting the form updates the config_entry, reloads it, and returns to the menu."""
    step = flow_factory(StepUpdatePolling)
    step.entry = type("obj", (), {"data": {CONF_BACKGROUND_POLLING: True}, "entry_id": "abc"})()

    result = await step.async_step_update_polling({CONF_BACKGROUND_POLLING: False})

    assert step.entry.data[CONF_BACKGROUND_POLLING] is False
    assert result["step_id"] == "main_menu"
