"""Tests for the RefreshDebouncer and entities_pending_refresh helpers."""

from custom_components.idf_mobilite_assistant.refresh import (
    RefreshDebouncer,
    entities_pending_refresh,
)


def test_first_signal_always_refreshes():
    """The very first signal must always trigger a refresh."""
    debouncer = RefreshDebouncer(min_interval_seconds=60, tolerance=0.05)

    assert debouncer.should_refresh(now=1000.0) is True


def test_signal_within_tolerance_is_not_ignored():
    """A signal received 58s after the previous one (>= 57s) is accepted."""
    debouncer = RefreshDebouncer(min_interval_seconds=60, tolerance=0.05)

    assert debouncer.should_refresh(now=0.0) is True
    assert debouncer.should_refresh(now=58.0) is True


def test_signal_below_tolerance_is_ignored():
    """A signal received 56s after the previous one (< 57s) is ignored."""
    debouncer = RefreshDebouncer(min_interval_seconds=60, tolerance=0.05)

    assert debouncer.should_refresh(now=0.0) is True
    assert debouncer.should_refresh(now=56.0) is False


def test_ignored_signal_does_not_reset_the_window():
    """An ignored signal must not push back the debounce window."""
    debouncer = RefreshDebouncer(min_interval_seconds=60, tolerance=0.05)

    assert debouncer.should_refresh(now=0.0) is True
    assert debouncer.should_refresh(now=56.0) is False  # ignored
    # Measured from t=0 (57s effective threshold), not from the ignored t=56 signal.
    assert debouncer.should_refresh(now=58.0) is True


def test_entities_pending_refresh_excludes_background_polling_entries():
    """Entries with background polling enabled must be excluded."""
    entities_by_entry = {
        "entry_a": ["sensor_a1", "sensor_a2"],
        "entry_b": ["sensor_b1"],
    }
    background_polling_by_entry = {"entry_a": True, "entry_b": False}

    assert entities_pending_refresh(entities_by_entry, background_polling_by_entry) == ["sensor_b1"]


def test_entities_pending_refresh_defaults_to_background_polling_enabled():
    """An entry missing from background_polling_by_entry defaults to enabled (excluded)."""
    entities_by_entry = {"entry_a": ["sensor_a1"]}

    assert entities_pending_refresh(entities_by_entry, {}) == []
