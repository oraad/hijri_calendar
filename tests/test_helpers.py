"""Test helper functions."""

import datetime as dt

import pytest
from freezegun.api import FrozenDateTimeFactory
from hijridate import Hijri
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from custom_components.hijri_calendar.calendar_common import scan_days
from custom_components.hijri_calendar.const import DAY_BOUNDARY_SUNSET
from custom_components.hijri_calendar.helpers import (
    format_hijri_dict,
    gregorian_to_hijri,
    hijri_to_gregorian,
    next_local_midnight,
    parse_hijri_date,
    resolve_effective_gregorian_date,
)
from custom_components.hijri_calendar.hijridate_locale import hijridate_language


def test_gregorian_to_hijri_known_date() -> None:
    """Test conversion for a known date."""
    hijri = gregorian_to_hijri(dt.date(2024, 4, 9))
    assert hijri.year == 1445
    assert hijri.month == 9
    assert hijri.day == 30


def test_hijri_to_gregorian_round_trip() -> None:
    """Test round-trip conversion."""
    hijri = Hijri(1446, 11, 17)
    gregorian = hijri_to_gregorian(hijri)
    assert gregorian_to_hijri(gregorian).datetuple() == hijri.datetuple()


def test_parse_hijri_date() -> None:
    """Test parsing ISO Hijri dates."""
    hijri = parse_hijri_date("1446-11-17")
    assert hijri.year == 1446
    assert hijri.month == 11
    assert hijri.day == 17


def test_format_hijri_dict() -> None:
    """Test formatted output includes expected keys."""
    hijri = Hijri(1446, 1, 1)
    result = format_hijri_dict(hijri, "en")
    assert result["hijri"] == "1446-01-01"
    assert result["month_name"] == hijri.month_name("en")
    assert "notation" in result
    assert "formatted" in result
    assert "formatted_eastern" in result
    assert "١" in result["formatted_eastern"]


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("de", "en"),
        ("pt-BR", "en"),
        ("zh-Hans", "en"),
        ("uk", "en"),
        ("bn", "bn"),
        ("ar", "ar"),
        ("tr", "tr"),
    ],
)
def test_hijridate_language(language: str, expected: str) -> None:
    """Test hijridate locale resolution for integration languages."""
    assert hijridate_language(language) == expected


def test_format_hijri_dict_german_uses_english_month_names() -> None:
    """German integration language still uses English hijridate month names."""
    hijri = Hijri(1446, 10, 15)
    result = format_hijri_dict(hijri, "de")
    assert result["month_name"] == hijri.month_name("en")


def test_parse_invalid_hijri_date() -> None:
    """Test invalid dates raise HomeAssistantError."""
    with pytest.raises(HomeAssistantError):
        parse_hijri_date("not-a-date")


BEIRUT_LATITUDE = 33.89
BEIRUT_LONGITUDE = 35.5
SUNSET_TODAY = dt.date(2026, 2, 18)


@pytest.fixture
async def beirut(hass: HomeAssistant) -> None:
    """Place Home Assistant in Beirut, where sunset is around 17:20 in February."""
    hass.config.latitude = BEIRUT_LATITUDE
    hass.config.longitude = BEIRUT_LONGITUDE
    await hass.config.async_set_time_zone("Asia/Beirut")


def _local(day: dt.date, hour: int) -> dt.datetime:
    return dt_util.as_local(
        dt.datetime.combine(day, dt.time(hour), tzinfo=dt_util.get_default_time_zone())
    )


@pytest.mark.usefixtures("beirut")
@pytest.mark.parametrize(
    ("now_hour", "reference_day", "expected"),
    [
        pytest.param(20, dt.date(2026, 2, 10), dt.date(2026, 2, 10), id="past_day"),
        pytest.param(12, None, SUNSET_TODAY, id="today_before_sunset"),
        pytest.param(20, None, dt.date(2026, 2, 19), id="today_after_sunset"),
        pytest.param(20, dt.date(2026, 2, 25), dt.date(2026, 2, 25), id="future_day"),
    ],
)
def test_resolve_effective_date_sunset(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    now_hour: int,
    reference_day: dt.date | None,
    expected: dt.date,
) -> None:
    """Test the sunset boundary compares the reference time, not the clock."""
    freezer.move_to(_local(SUNSET_TODAY, now_hour))
    reference = (
        None
        if reference_day is None
        else dt_util.start_of_local_day(_local(reference_day, 0))
    )

    assert (
        resolve_effective_gregorian_date(
            hass, DAY_BOUNDARY_SUNSET, 0, reference=reference
        )
        == expected
    )


@pytest.mark.usefixtures("beirut")
def test_scan_days_sunset_today_and_tomorrow_differ(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test calendar days after today's sunset keep consecutive Hijri dates."""
    freezer.move_to(_local(SUNSET_TODAY, 20))

    days = scan_days(
        hass,
        DAY_BOUNDARY_SUNSET,
        0,
        SUNSET_TODAY,
        SUNSET_TODAY + dt.timedelta(days=1),
    )

    assert [day.gregorian_date for day in days] == [
        SUNSET_TODAY,
        SUNSET_TODAY + dt.timedelta(days=1),
    ]
    assert days[1].hijri_day != days[0].hijri_day


@pytest.mark.parametrize(
    ("zone", "now", "expected_utc"),
    [
        ("Asia/Beirut", "2026-03-27T10:00:00+00:00", "2026-03-27T22:00:00+00:00"),
        # Lebanon springs forward at 00:00 on 2026-03-29: midnight does not exist,
        # the day starts at 01:00 local (22:00 UTC the day before).
        ("Asia/Beirut", "2026-03-28T10:00:00+00:00", "2026-03-28T22:00:00+00:00"),
        ("Asia/Beirut", "2026-03-29T10:00:00+00:00", "2026-03-29T21:00:00+00:00"),
        # Europe/London falls back on 2026-10-25 (25-hour day).
        ("Europe/London", "2026-10-25T12:00:00+00:00", "2026-10-26T00:00:00+00:00"),
        ("Europe/London", "2026-10-24T12:00:00+00:00", "2026-10-24T23:00:00+00:00"),
    ],
)
async def test_next_local_midnight_on_dst_days(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    zone: str,
    now: str,
    expected_utc: str,
) -> None:
    """Test the next local midnight is the next local date's start, DST or not."""
    await hass.config.async_set_time_zone(zone)
    freezer.move_to(now)

    midnight = next_local_midnight()

    assert midnight.astimezone(dt.UTC) == dt.datetime.fromisoformat(expected_utc)
    assert midnight.date() == dt_util.now().date() + dt.timedelta(days=1)
