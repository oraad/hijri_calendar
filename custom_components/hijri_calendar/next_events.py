"""Compute the next event of each Hijri calendar for the coordinator cache."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

from homeassistant.components.calendar import CalendarEvent
from homeassistant.util import dt as dt_util

from .calendar_common import (
    CalendarEventConfig,
    DayObservances,
    scan_days,
)
from .calendar_events import build_calendar_events
from .const import HijriLanguage
from .history_calendar_events import build_history_calendar_events
from .month_start_calendar_events import build_month_start_calendar_events

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

KEY_OBSERVANCES = "hijri_events"
KEY_HISTORY = "islamic_history"
KEY_MONTH_STARTS = "hijri_month_starts"

NEXT_EVENT_HORIZON_DAYS = 365
# Look back far enough to report the real start of an ongoing multi-day span
# (Ramadan lasts up to 30 days).
NEXT_EVENT_LOOKBACK_DAYS = 31

type _Builder = Callable[..., list[CalendarEvent]]

_BUILDERS: Mapping[str, _Builder] = {
    KEY_OBSERVANCES: build_calendar_events,
    KEY_HISTORY: build_history_calendar_events,
    KEY_MONTH_STARTS: build_month_start_calendar_events,
}


def pick_next_event(
    events: list[CalendarEvent], now: dt.datetime
) -> CalendarEvent | None:
    """Return the first event (by start) that has not ended yet."""
    upcoming = [event for event in events if event.end_datetime_local > now]
    if not upcoming:
        return None
    return min(upcoming, key=lambda event: event.start_datetime_local)


def compute_next_events(
    hass: HomeAssistant,
    day_boundary: str,
    offset_days: int,
    languages: Mapping[str, HijriLanguage],
    now: dt.datetime,
) -> dict[str, CalendarEvent | None]:
    """
    Return the current or next event of every calendar.

    Synchronous and CPU bound: run it in the executor. It only reads Home
    Assistant's location and the translation cache, as the other helpers of this
    integration that already run in the executor do.
    """
    today = now.date()
    first = today - dt.timedelta(days=NEXT_EVENT_LOOKBACK_DAYS)
    last = today + dt.timedelta(days=NEXT_EVENT_HORIZON_DAYS)
    days: list[DayObservances] = scan_days(hass, day_boundary, offset_days, first, last)
    start = dt_util.start_of_local_day(first)
    end = dt_util.start_of_local_day(last)

    next_events: dict[str, CalendarEvent | None] = {}
    for key, builder in _BUILDERS.items():
        config = CalendarEventConfig(
            display_language=languages[key],
            day_boundary=day_boundary,
            offset_days=offset_days,
        )
        events = builder(hass, config, start, end, days=days)
        next_events[key] = pick_next_event(events, now)
    return next_events
