"""Calendar platform for hijri_calendar."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable

from homeassistant.components.calendar import (
    CalendarEntity,
    CalendarEntityDescription,
    CalendarEvent,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .calendar_common import CalendarEventConfig
from .calendar_events import build_calendar_events
from .data import HijriCalendarConfigEntry
from .entity import HijriCalendarEntity
from .history_calendar_events import build_history_calendar_events
from .month_start_calendar_events import build_month_start_calendar_events

PARALLEL_UPDATES = 0

OBSERVANCES_CALENDAR_DESCRIPTION = CalendarEntityDescription(
    key="hijri_events",
    translation_key="hijri_events",
)

HISTORY_CALENDAR_DESCRIPTION = CalendarEntityDescription(
    key="islamic_history",
    translation_key="islamic_history",
)

MONTH_STARTS_CALENDAR_DESCRIPTION = CalendarEntityDescription(
    key="hijri_month_starts",
    translation_key="hijri_month_starts",
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: HijriCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Hijri calendar events."""
    async_add_entities(
        [
            HijriObservancesCalendarEntity(config_entry),
            IslamicHistoryCalendarEntity(config_entry),
            HijriMonthStartsCalendarEntity(config_entry),
        ]
    )


class _HijriCalendarBase(HijriCalendarEntity, CalendarEntity):
    """Shared calendar behavior."""

    _builder: Callable[..., list[CalendarEvent]]

    def __init__(
        self,
        config_entry: HijriCalendarConfigEntry,
        description: CalendarEntityDescription,
    ) -> None:
        """Initialize the calendar entity."""
        super().__init__(config_entry, description)

    def _update_times(self) -> list[dt.datetime | None]:
        """Return update times; calendar refreshes via coordinator."""
        return []

    def _event_config(self) -> CalendarEventConfig:
        """Return the event builder settings for this calendar."""
        raise NotImplementedError

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next event, cached by the coordinator."""
        return self.coordinator.data.next_events.get(self.entity_description.key)

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: dt.datetime,
        end_date: dt.datetime,
    ) -> list[CalendarEvent]:
        """Return calendar events within a datetime range."""
        # The scan is CPU bound (hijridate + astral): keep it off the event loop.
        return await hass.async_add_executor_job(
            self._builder,
            hass,
            self._event_config(),
            start_date,
            end_date,
        )


class HijriObservancesCalendarEntity(_HijriCalendarBase):
    """Calendar of Hijri observances mapped to Gregorian dates."""

    entity_description = OBSERVANCES_CALENDAR_DESCRIPTION
    _builder = staticmethod(build_calendar_events)

    def __init__(self, config_entry: HijriCalendarConfigEntry) -> None:
        """Initialize the calendar entity."""
        super().__init__(config_entry, OBSERVANCES_CALENDAR_DESCRIPTION)

    def _event_config(self) -> CalendarEventConfig:
        coordinator = self.coordinator
        return CalendarEventConfig(
            display_language=coordinator.observances_display_language,
            day_boundary=coordinator.day_boundary,
            offset_days=coordinator.offset_days,
        )


class IslamicHistoryCalendarEntity(_HijriCalendarBase):
    """Calendar of Islamic historical milestones."""

    entity_description = HISTORY_CALENDAR_DESCRIPTION
    _builder = staticmethod(build_history_calendar_events)

    def __init__(self, config_entry: HijriCalendarConfigEntry) -> None:
        """Initialize the history calendar entity."""
        super().__init__(config_entry, HISTORY_CALENDAR_DESCRIPTION)

    def _event_config(self) -> CalendarEventConfig:
        coordinator = self.coordinator
        return CalendarEventConfig(
            display_language=coordinator.history_display_language,
            day_boundary=coordinator.day_boundary,
            offset_days=coordinator.offset_days,
        )


class HijriMonthStartsCalendarEntity(_HijriCalendarBase):
    """Calendar of Hijri month starts (first day of each Hijri month)."""

    entity_description = MONTH_STARTS_CALENDAR_DESCRIPTION
    _builder = staticmethod(build_month_start_calendar_events)

    def __init__(self, config_entry: HijriCalendarConfigEntry) -> None:
        """Initialize the month-starts calendar entity."""
        super().__init__(config_entry, MONTH_STARTS_CALENDAR_DESCRIPTION)

    def _event_config(self) -> CalendarEventConfig:
        coordinator = self.coordinator
        return CalendarEventConfig(
            display_language=coordinator.month_starts_display_language,
            day_boundary=coordinator.day_boundary,
            offset_days=coordinator.offset_days,
        )
