"""Test localization helpers."""

import threading
from unittest.mock import patch

import pytest
from hijridate import Hijri
from homeassistant.helpers import translation

from custom_components.hijri_calendar.const import DOMAIN
from custom_components.hijri_calendar.holidays import (
    HOLIDAY_NONE,
    HOLIDAY_RAMADAN,
    TYPE_EID,
    TYPE_RAMADAN,
)
from custom_components.hijri_calendar.locale import (
    format_hijri_display,
    holiday_display_name,
    holiday_type_display_name,
    preload_calendar_content,
    to_eastern_arabic_numerals,
)


def test_to_eastern_arabic_numerals() -> None:
    """Test Western to Eastern Arabic digit conversion."""
    assert to_eastern_arabic_numerals("1446-10-15") == "١٤٤٦-١٠-١٥"
    assert to_eastern_arabic_numerals(15) == "١٥"


def test_format_hijri_display_english() -> None:
    """Test formatted display in English with Western digits."""
    hijri = Hijri(1446, 10, 15)
    result = format_hijri_display(hijri, "en", eastern_digits=False)
    assert "15" in result
    assert "Shawwal" in result
    assert "1446" in result
    assert "AH" in result


def test_format_hijri_display_arabic_eastern() -> None:
    """Test formatted display in Arabic with Eastern digits."""
    hijri = Hijri(1446, 10, 15)
    result = format_hijri_display(hijri, "ar", eastern_digits=True)
    assert "شوال" in result
    assert "١٥" in result
    assert "١٤٤٦" in result
    assert "هـ" in result
    assert "15" not in result


def test_format_hijri_display_bengali() -> None:
    """Test formatted display uses hijridate Bengali month names."""
    hijri = Hijri(1446, 10, 15)
    result = format_hijri_display(hijri, "bn", eastern_digits=False)
    assert "রমজান" not in result  # month 10 is Shawwal
    assert "শাওয়াল" in result
    assert "1446" in result


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("en", "Ramadan"),
        ("ar", "رمضان"),
        ("tr", "Ramazan"),
        ("de", "Ramadan"),
        ("fr", "Ramadan"),
        ("fa", "رمضان"),
        ("zh-Hans", "斋月"),
    ],
)
async def test_holiday_display_name(hass, language: str, expected: str) -> None:
    """Test localized holiday state names via HA translations."""
    await translation.async_get_translations(
        hass, language, "entity", integrations=[DOMAIN]
    )
    assert holiday_display_name(hass, HOLIDAY_RAMADAN, language) == expected


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("en", "Ramadan"),
        ("ar", "رمضان"),
        ("tr", "Ramazan"),
    ],
)
async def test_holiday_type_display_name(hass, language: str, expected: str) -> None:
    """Test localized holiday type labels via HA translations."""
    await translation.async_get_translations(
        hass, language, "entity", integrations=[DOMAIN]
    )
    assert holiday_type_display_name(hass, TYPE_RAMADAN, language) == expected


async def test_holiday_none_display_name(hass) -> None:
    """Test localized label when no holiday is active."""
    for language, expected in (("en", "None"), ("ar", "لا يوجد"), ("tr", "Yok")):
        await translation.async_get_translations(
            hass, language, "entity", integrations=[DOMAIN]
        )
        assert holiday_display_name(hass, HOLIDAY_NONE, language) == expected


async def test_holiday_type_eid_arabic(hass) -> None:
    """Test a non-ramadan holiday type translation."""
    await translation.async_get_translations(
        hass, "ar", "entity", integrations=[DOMAIN]
    )
    assert holiday_type_display_name(hass, TYPE_EID, "ar") == "عيد"


async def test_calendar_content_preloaded_in_executor(hass, mock_config_entry) -> None:
    """Test setup warms the calendar content cache off the event loop."""
    threads: list[int] = []
    real = preload_calendar_content

    def spy(languages) -> None:
        threads.append(threading.get_ident())
        real(languages)

    mock_config_entry.add_to_hass(hass)
    with patch("custom_components.hijri_calendar.preload_calendar_content", spy):
        assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    assert threads
    assert threading.get_ident() not in threads
