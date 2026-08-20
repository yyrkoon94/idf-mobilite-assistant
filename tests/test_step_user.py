"""Tests for the StepUser initial flow logic."""

from custom_components.idf_mobilite_assistant.const import CONF_API_KEY, CONF_BACKGROUND_POLLING
from custom_components.idf_mobilite_assistant.steps.user import StepUser
import pytest


@pytest.mark.asyncio
async def test_step_user_redirect_if_existing(flow_factory):
    """Ensure the user is redirected to the main menu if a config already exists."""
    step = flow_factory(StepUser)
    step._async_current_entries = lambda: [type("obj", (), {})()]

    result = await step.async_step_user()
    assert result["step_id"] == "main_menu"


@pytest.mark.asyncio
async def test_step_user_stores_background_polling_choice(flow_factory):
    """Submitting the form must record the background_polling choice for later steps."""
    step = flow_factory(StepUser)
    step._async_current_entries = lambda: []

    async def fake_search_stop_area():
        return {"step_id": "search_stop_area"}

    step.async_step_search_stop_area = fake_search_stop_area

    await step.async_step_user({CONF_API_KEY: "my-key", CONF_BACKGROUND_POLLING: False})

    assert step.api_key == "my-key"
    assert step.background_polling is False
