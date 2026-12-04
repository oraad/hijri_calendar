"""Test the cached current/next event of the Hijri calendars."""

from __future__ import annotations

import datetime as dt
import threading
from typing import Any
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from custom_components.hijri_calendar.calendar_common import DayObservances, scan_days
from custom_components.hijri_calendar.const import DAY_BOUNDARY_SUNSET, DOMAIN
from custom_components.hijri_calendar.next_events import (
    KEY_OBSERVANCES,
    compute_next_events,
)

# Ramadan 1447 AH: 18 February - 19 March 2026.
DURING_RAMADAN = dt.datetime(2026, 3, 1, 12, 0, tzinfo=dt.UTC)
BEFORE_RAMADAN = dt.datetime(2026, 1, 15, 12, 0, tzinfo=dt.UTC)


def _entity_id(hass: HomeAssistant, entry_id: str, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(
        "calendar", DOMAIN, f"{entry_id}-{key}"
    )
    assert entity_id is not None
    return entity_id


async def test_ongoing_all_day_event_keeps_calendar_on(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_config_entry,
) -> None:
    """Test an ongoing Ramadan span is the current event and the state is on."""
    freezer.move_to(DURING_RAMADAN)
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get(
        _entity_id(hass, mock_config_entry.entry_id, "hijri_events")
    )
    assert state is not None
    assert state.state == STATE_ON
    assert "Ramadan" in state.attributes["message"]
    # The real start of the span is reported, not the day the scan began.
    assert state.attributes["start_time"].startswith("2026-02-18")


async def test_calendar_off_and_next_event_before_ramadan(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_config_entry,
) -> None:
    """Test the next event is reported (state off) outside any event."""
    freezer.move_to(BEFORE_RAMADAN)
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get(
        _entity_id(hass, mock_config_entry.entry_id, "hijri_events")
    )
    assert state is not None
    assert state.state == STATE_OFF
    assert state.attributes["message"]
    assert state.attributes["start_time"] > "2026-01-15"


async def test_event_property_uses_cache_only(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_config_entry,
) -> None:
    """Test reading the event never rescans days."""
    freezer.move_to(DURING_RAMADAN)
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    entity = hass.data["entity_components"]["calendar"].get_entity(
        _entity_id(hass, mock_config_entry.entry_id, "hijri_events")
    )

    with patch(
        "custom_components.hijri_calendar.calendar_common.scan_days",
        side_effect=AssertionError("scan on read"),
    ):
        assert entity.event is not None
        assert entity.event is entity.event


async def test_cache_recomputed_on_coordinator_refresh(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_config_entry,
) -> None:
    """Test the cached event follows the date on coordinator refresh."""
    freezer.move_to(BEFORE_RAMADAN)
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    entity_id = _entity_id(hass, mock_config_entry.entry_id, "hijri_events")
    assert hass.states.get(entity_id).state == STATE_OFF

    freezer.move_to(DURING_RAMADAN)
    await mock_config_entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert hass.states.get(entity_id).state == STATE_ON


async def test_async_get_events_runs_in_executor(
    hass: HomeAssistant, setup_integration
) -> None:
    """Test the range scan runs off the event loop thread."""
    entity = hass.data["entity_components"]["calendar"].get_entity(
        _entity_id(hass, setup_integration.entry_id, "hijri_events")
    )
    loop_thread = threading.get_ident()
    seen: list[int] = []
    real = scan_days

    def spy(*args: Any, **kwargs: Any) -> list[DayObservances]:
        seen.append(threading.get_ident())
        return real(*args, **kwargs)

    start = dt_util.now()
    with patch("custom_components.hijri_calendar.calendar_events.scan_days", spy):
        events = await entity.async_get_events(
            hass, start, start + dt.timedelta(days=60)
        )

    assert isinstance(events, list)
    assert seen
    assert loop_thread not in seen


async def test_polar_sunset_days_are_skipped_not_fatal(
    hass: HomeAssistant,
) -> None:
    """Test days without sunset raise HomeAssistantError inside scan and are skipped."""
    hass.config.latitude = 89.0
    hass.config.longitude = 0.0
    await hass.config.async_set_time_zone("UTC")
    day = dt.date(2026, 6, 21)  # polar day: the sun never sets

    assert scan_days(hass, DAY_BOUNDARY_SUNSET, 0, day, day) == []


async def test_compute_next_events_keys(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test compute_next_events returns every calendar key."""
    freezer.move_to(DURING_RAMADAN)
    result = compute_next_events(
        hass,
        "midnight",
        0,
        {KEY_OBSERVANCES: "en", "islamic_history": "en", "hijri_month_starts": "en"},
        dt_util.now(),
    )
    assert set(result) == {KEY_OBSERVANCES, "islamic_history", "hijri_month_starts"}
    assert result[KEY_OBSERVANCES] is not None
