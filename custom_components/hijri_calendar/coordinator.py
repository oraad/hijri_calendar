"""Data update coordinator for Hijri calendar."""

from __future__ import annotations

import datetime as dt
import logging

import homeassistant.util.dt as dt_util
from homeassistant.const import CONF_LANGUAGE
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import event
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .calendar_common import resolve_calendar_display_language
from .const import (
    CONF_DAY_BOUNDARY,
    CONF_HIJRI_MONTH_STARTS_CALENDAR_LANGUAGE,
    CONF_ISLAMIC_HISTORY_CALENDAR_LANGUAGE,
    CONF_OBSERVANCES_CALENDAR_LANGUAGE,
    CONF_OFFSET_DAYS,
    DAY_BOUNDARY_SUNSET,
    DEFAULT_CALENDAR_LANGUAGE,
    DEFAULT_DAY_BOUNDARY,
    DEFAULT_LANGUAGE,
    DEFAULT_OFFSET_DAYS,
    DOMAIN,
    HijriLanguage,
)
from .data import HijriCalendarConfigEntry, HijriCalendarData
from .helpers import (
    async_gregorian_to_hijri,
    async_resolve_effective_gregorian_date,
    next_sunset,
)
from .next_events import (
    KEY_HISTORY,
    KEY_MONTH_STARTS,
    KEY_OBSERVANCES,
    compute_next_events,
)
from .repairs import async_update_sunset_repairs

_LOGGER = logging.getLogger(__name__)


class HijriCalendarUpdateCoordinator(DataUpdateCoordinator[HijriCalendarData]):
    """Coordinator for Hijri calendar data."""

    config_entry: HijriCalendarConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: HijriCalendarConfigEntry,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=config_entry)
        self._unsub_sunset: CALLBACK_TYPE | None = None

    @property
    def language(self) -> str:
        """Return configured language."""
        return self.config_entry.data.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)

    @property
    def day_boundary(self) -> str:
        """Return configured day boundary."""
        return self.config_entry.data.get(CONF_DAY_BOUNDARY, DEFAULT_DAY_BOUNDARY)

    @property
    def offset_days(self) -> int:
        """Return configured offset in days."""
        return int(self.config_entry.options.get(CONF_OFFSET_DAYS, DEFAULT_OFFSET_DAYS))

    @property
    def observances_calendar_language(self) -> str:
        """Return observances calendar language option."""
        return str(
            self.config_entry.options.get(
                CONF_OBSERVANCES_CALENDAR_LANGUAGE, DEFAULT_CALENDAR_LANGUAGE
            )
        )

    @property
    def islamic_history_calendar_language(self) -> str:
        """Return Islamic history calendar language option."""
        return str(
            self.config_entry.options.get(
                CONF_ISLAMIC_HISTORY_CALENDAR_LANGUAGE, DEFAULT_CALENDAR_LANGUAGE
            )
        )

    @property
    def hijri_month_starts_calendar_language(self) -> str:
        """Return Hijri month-starts calendar language option."""
        return str(
            self.config_entry.options.get(
                CONF_HIJRI_MONTH_STARTS_CALENDAR_LANGUAGE, DEFAULT_CALENDAR_LANGUAGE
            )
        )

    @property
    def observances_display_language(self) -> HijriLanguage:
        """Return resolved language for observances calendar text."""
        return resolve_calendar_display_language(
            self.language,  # type: ignore[arg-type]
            self.observances_calendar_language,
        )

    @property
    def history_display_language(self) -> HijriLanguage:
        """Return resolved language for history calendar text."""
        return resolve_calendar_display_language(
            self.language,  # type: ignore[arg-type]
            self.islamic_history_calendar_language,
        )

    @property
    def month_starts_display_language(self) -> HijriLanguage:
        """Return resolved language for month-starts calendar text."""
        return resolve_calendar_display_language(
            self.language,  # type: ignore[arg-type]
            self.hijri_month_starts_calendar_language,
        )

    async def _async_update_data(self) -> HijriCalendarData:
        """Compute Hijri date for the effective Gregorian day."""
        effective_gdate = await async_resolve_effective_gregorian_date(
            self.hass,
            self.day_boundary,
            self.offset_days,
        )
        hijri = await async_gregorian_to_hijri(self.hass, effective_gdate)

        next_midnight = dt_util.start_of_local_day() + dt.timedelta(days=1)
        _LOGGER.debug(
            "Updated Hijri date: %s (Gregorian %s), next refresh at %s",
            hijri.isoformat(),
            effective_gdate,
            next_midnight,
        )

        if self._unsub_refresh:
            self._unsub_refresh()
        self._unsub_refresh = event.async_track_point_in_time(
            self.hass, self._handle_scheduled_update, next_midnight
        )

        if self._unsub_sunset:
            self._unsub_sunset()
            self._unsub_sunset = None

        if self.day_boundary == DAY_BOUNDARY_SUNSET:
            sunset = next_sunset(self.hass)
            if sunset is not None and sunset < next_midnight:
                self._unsub_sunset = event.async_track_point_in_time(
                    self.hass, self._handle_scheduled_update, sunset
                )

        await async_update_sunset_repairs(self.hass, self.config_entry)

        next_events = await self.hass.async_add_executor_job(
            compute_next_events,
            self.hass,
            self.day_boundary,
            self.offset_days,
            {
                KEY_OBSERVANCES: self.observances_display_language,
                KEY_HISTORY: self.history_display_language,
                KEY_MONTH_STARTS: self.month_starts_display_language,
            },
            dt_util.now(),
        )

        return HijriCalendarData(
            language=self.language,
            day_boundary=self.day_boundary,
            offset_days=self.offset_days,
            gregorian_date=effective_gdate,
            hijri=hijri,
            next_events=next_events,
        )

    async def async_shutdown(self) -> None:
        """Cancel sunset timer before base shutdown clears midnight refresh."""
        if self._unsub_sunset:
            self._unsub_sunset()
            self._unsub_sunset = None
        await super().async_shutdown()

    @callback
    def _handle_scheduled_update(self, _now: dt.datetime) -> None:
        """Handle scheduled refresh at midnight or sunset."""
        self.hass.async_create_task(self.async_request_refresh())
