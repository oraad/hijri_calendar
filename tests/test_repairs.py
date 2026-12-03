"""Test repair issues."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.const import CONF_LANGUAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hijri_calendar.const import (
    CONF_DAY_BOUNDARY,
    DAY_BOUNDARY_SUNSET,
    DOMAIN,
)
from custom_components.hijri_calendar.repairs import (
    ISSUE_SUNSET_UNAVAILABLE,
    ISSUES_SUPPORT_CONFIG_ENTRY,
)


@pytest.fixture
def sunset_entry() -> MockConfigEntry:
    """Return a config entry using the sunset boundary."""
    return MockConfigEntry(
        domain=DOMAIN,
        data={CONF_LANGUAGE: "en", CONF_DAY_BOUNDARY: DAY_BOUNDARY_SUNSET},
        version=2,
        unique_id=DOMAIN,
    )


def _issue_id(entry: MockConfigEntry) -> str:
    return f"{ISSUE_SUNSET_UNAVAILABLE}_{entry.entry_id}"


async def _setup_polar(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """
    Set up the entry while sunset is unavailable for the next day.

    The coordinator only reaches the repairs step when today's sunset exists but
    tomorrow's does not (polar edge), which is simulated with next_sunset.
    """
    entry.add_to_hass(hass)
    with patch(
        "custom_components.hijri_calendar.repairs.next_sunset", return_value=None
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()


async def test_sunset_issue_created_when_sun_never_sets(
    hass: HomeAssistant, sunset_entry: MockConfigEntry
) -> None:
    """Test a sunset-unavailable issue is created, bound to the entry if supported."""
    await _setup_polar(hass, sunset_entry)

    issue = ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry))
    assert issue is not None
    if ISSUES_SUPPORT_CONFIG_ENTRY:
        assert issue.config_entry_id == sunset_entry.entry_id


async def test_sunset_issue_cleared_when_sunset_returns(
    hass: HomeAssistant, sunset_entry: MockConfigEntry
) -> None:
    """Test the issue is deleted again once sunset is available."""
    await _setup_polar(hass, sunset_entry)

    await sunset_entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry)) is None


@pytest.mark.parametrize("supported", [True, False])
async def test_unload_clears_issue_only_for_unbound_issues(
    hass: HomeAssistant, sunset_entry: MockConfigEntry, *, supported: bool
) -> None:
    """Test unload deletes the issue only when HA does not own it via the entry."""
    with patch(
        "custom_components.hijri_calendar.ISSUES_SUPPORT_CONFIG_ENTRY",
        supported,
    ):
        await _setup_polar(hass, sunset_entry)
        assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry))

        await hass.config_entries.async_unload(sunset_entry.entry_id)
        await hass.async_block_till_done()

    remaining = ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry))
    assert (remaining is not None) is supported


async def test_remove_entry_deletes_issue(
    hass: HomeAssistant, sunset_entry: MockConfigEntry
) -> None:
    """Test removing the config entry removes the issue."""
    await _setup_polar(hass, sunset_entry)
    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry))

    await hass.config_entries.async_remove(sunset_entry.entry_id)
    await hass.async_block_till_done()

    assert ir.async_get(hass).async_get_issue(DOMAIN, _issue_id(sunset_entry)) is None
