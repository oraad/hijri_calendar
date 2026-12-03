# Hijri Calendar

Hijri Calendar adds the Islamic (Hijri) calendar to Home Assistant. It calculates dates with the [Umm al-Qura](https://hijridate.readthedocs.io/) calendar through the [hijridate](https://pypi.org/project/hijridate/) library, and it provides a Hijri date sensor, holiday and Ramadan/Eid/Hajj sensors, three calendars, and services to convert dates and align with local moon-sighting announcements.

Use it, for example, to show today's Hijri date on a dashboard, or to switch scenes when Ramadan or Eid starts.

<!-- ha-marketplace:exclude-start -->
[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![homeassistant](https://img.shields.io/badge/Home%20Assistant-2026.3.0+-blue.svg)](https://www.home-assistant.io/)
[![quality scale](https://img.shields.io/badge/quality%20scale-platinum%20(self--assessed)-99d0ff.svg)](https://www.home-assistant.io/docs/quality_scale/)

## Installation

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=oraad&repository=hijri_calendar&category=integration)

The badge above opens the repository in HACS before Home Assistant 2026.11 and in the Marketplace from 2026.11. The Marketplace is HACS built into Home Assistant 2026.11 and newer. From 2026.11 Home Assistant blocks the old HACS custom integration, so use the Marketplace there.

### Marketplace (Home Assistant 2026.11 or newer, recommended)

1. Open the [repository in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=oraad&repository=hijri_calendar&category=integration), or go to **Settings → Marketplace**.
2. If **Hijri Calendar** is not listed, add the repository `oraad/hijri_calendar` with category **Integration**.
3. Install **Hijri Calendar**, and restart Home Assistant if asked.
4. Continue with [Configuration](#configuration).

### HACS (Home Assistant older than 2026.11)

1. In HACS, open **Custom repositories** (⋮ menu).
2. Add `https://github.com/oraad/hijri_calendar` with type **Integration**.
3. Download **Hijri Calendar** and restart Home Assistant.
4. Continue with [Configuration](#configuration).

The Marketplace and HACS install the latest published **GitHub release** (`hijri_calendar.zip`), not the default branch. Enable **Show beta versions** to see pre-releases such as `v0.1.0-beta.x`.

### Manual

1. Download `hijri_calendar.zip` from the latest [GitHub release](https://github.com/oraad/hijri_calendar/releases).
2. Extract it to `config/custom_components/hijri_calendar/`.
3. Restart Home Assistant.
4. Continue with [Configuration](#configuration).

<!-- ha-marketplace:exclude-end -->

## Prerequisites

- Home Assistant **2026.3.0** or newer.
- A Home Assistant **location** (**Settings → System → General**). It is only needed when you choose the *After sunset* day boundary, so Home Assistant can compute sunset.

## Configuration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hijri_calendar)

Use the badge above, or:

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Hijri Calendar**.
3. Fill in the form:

**Language**
: Language of the integration UI, holiday names, calendar descriptions and formatted date text. See [Supported languages](#supported-languages).

**Day boundary**
: When the Hijri day changes: at *Local midnight* (default) or *After sunset*.

Only one Hijri Calendar entry can be configured. To change language or day boundary later, use **Reconfigure** on the integration entry.

## Configuration options

Open **Settings → Devices & services → Hijri Calendar → Configure**.

**Day offset**
: −2 to +2 days. Shifts displayed dates when your locality announces a different day than Umm al-Qura. You can also set it with the `calibrate_date` or `set_day_offset` actions. Changing it reloads the integration.

**Observances calendar language** and **Islamic history calendar language**
: Show each calendar's event titles and descriptions in the integration language (default) or Arabic. Reference links match the selected language.

**Month starts calendar language**
: Show month-start event text in the integration language (default) or any supported integration language. Reference links match the selected language.

### Supported languages

The integration supports **20** [Home Assistant language codes](https://developers.home-assistant.io/docs/translations/):

| Code | Language | Hijri month/day names in date attributes |
|------|----------|------------------------------------------|
| `en` | English | English (hijridate) |
| `ar` | Arabic | Arabic (hijridate) |
| `bn` | Bengali | Bengali (hijridate) |
| `tr` | Turkish | Turkish (hijridate) |
| `de` | German | English fallback |
| `es` | Spanish | English fallback |
| `fr` | French | English fallback |
| `it` | Italian | English fallback |
| `nl` | Dutch | English fallback |
| `pl` | Polish | English fallback |
| `pt` | Portuguese | English fallback |
| `pt-BR` | Portuguese (Brazil) | English fallback |
| `ru` | Russian | English fallback |
| `uk` | Ukrainian | English fallback |
| `zh-Hans` | Chinese (Simplified) | English fallback |
| `ja` | Japanese | English fallback |
| `ko` | Korean | English fallback |
| `he` | Hebrew | English fallback |
| `fa` | Persian | English fallback |
| `id` | Indonesian | English fallback |

Holiday names, config flow labels, service text, and calendar event descriptions are fully localized for every language above. The [hijridate](https://hijridate.readthedocs.io/) library only provides native Hijri/Gregorian month and day names for `en`, `ar`, `bn`, and `tr`. For all other integration languages, `sensor.hijri_date` attributes such as `month_name` and `formatted` use **English** month names while the rest of the UI stays localized.

Eastern Arabic numerals in `formatted_eastern` apply when the integration language is `ar` only.

## Supported functionality

### Sensors

**Hijri date** (`sensor.hijri_date`)
- Description: today's Hijri date as ISO text, for example `1447-02-29`, so automations can use it.
- Remarks: the state is text, not a `date` device class, because a Hijri date such as `1447-02-29` is not a valid Gregorian date. Attributes: `hijri_year`, `hijri_month`, `hijri_day`, `month_name`, `day_name`, `gregorian_date` (the matching Gregorian date, ISO), `formatted` (localized with Western digits, for example `15 Shawwal 1446 AH`) and `formatted_eastern` (Eastern Arabic numerals, for example `١٥ شوال ١٤٤٦ هـ`).

**Holiday** (`sensor.holiday`)
- Description: id of the primary active holiday (`none`, `ramadan`, …), shown with a localized label.
- Remarks: attributes `ids`, `names` and `types` list all holidays when several apply.

**Days in Hijri month** and **Days in Hijri year**
- Description: length of the current Hijri month or year.
- Remarks: disabled by default.

**Days until Ramadan** and **Days until Eid al-Fitr**
- Description: days until 1 Ramadan, or until 1 Shawwal.
- Remarks: disabled by default.

### Binary sensors

**Ramadan** (`binary_sensor.ramadan`)
- Description: on during Ramadan.

**Eid al-Fitr** (`binary_sensor.eid_al_fitr`)
- Description: on on 1 Shawwal.

**Eid al-Adha** (`binary_sensor.eid_al_adha`)
- Description: on on 10 Dhul Hijjah.

**Hajj season** (`binary_sensor.hajj_season`)
- Description: on during Hajj days 8–13 Dhul Hijjah.

### Calendars

Three calendar entities appear under **Settings → Devices & services → Calendar**, on the Calendar dashboard, and in `calendar.get_events` automations. They use the same Umm al-Qura rules, **day offset** and **day boundary** as the sensors. A calendar entity is `on` while one of its events is ongoing (for example during Ramadan or an Eid), and events are computed off the Home Assistant event loop.

**Observances** (`calendar.hijri_events`)
- Description: religious observances: Ramadan and Hajj season as single multi-day all-day entries; Eid al-Fitr, Eid al-Adha, Ashura, Islamic New Year, Laylat al-Qadr and others on their mapped Gregorian days.
- Remarks: events include a short description and a reference link (language follows the observances calendar language option).

**Islamic history** (`calendar.islamic_history`)
- Description: recurring anniversaries of curated milestones (Badr, conquest of Mecca, fall of Constantinople, and others).
- Remarks: descriptions include the original AH year and a reference link (language follows the Islamic history calendar language option).

**Month starts** (`calendar.hijri_month_starts`)
- Description: one all-day event on the first day of each Hijri month (12 per Hijri year).
- Remarks: summaries use localized month names where hijridate provides them (`en`, `ar`, `bn`, `tr`); other languages use English month names with localized template text. Descriptions include the AH year and a reference link.

## Actions

The actions are available in **Developer tools → Actions** and in automations. They are registered once at startup.

### `hijri_calendar.convert_to_hijri`

Convert a Gregorian date to Hijri.

```yaml
action: hijri_calendar.convert_to_hijri
data:
  date: "2025-04-14"
  language: "ar"
```

### `hijri_calendar.convert_to_gregorian`

Convert a Hijri date (ISO `YYYY-MM-DD`) to Gregorian.

```yaml
action: hijri_calendar.convert_to_gregorian
data:
  date: "1446-10-15"
  language: "en"
```

### `hijri_calendar.calibrate_date`

Calibrate **today** (per your day boundary) and save the integration day offset. Provide **either**:

- `offset` (−2 to +2): add to the current offset (e.g. `1` bumps the stored offset by one day). The resulting stored offset must stay within −2 to +2; otherwise the action fails with an error instead of clamping it.
- `hijri`: announced Hijri date for today (ISO); the action computes and saves the required offset. If that offset is outside −2 to +2, the action fails with an error and nothing is saved.

```yaml
# Nudge offset by one day
action: hijri_calendar.calibrate_date
data:
  offset: 1

# Or set from the announced Hijri date
action: hijri_calendar.calibrate_date
data:
  hijri: "1446-10-15"
  language: "en"
```

### `hijri_calendar.set_day_offset`

Save a **day offset** (−2 to +2) to integration options (reloads the integration).

```yaml
action: hijri_calendar.set_day_offset
data:
  offset: 1
```

Both `calibrate_date` and `set_day_offset` raise a validation error when no Hijri Calendar entry is loaded. `calibrate_date` also raises one when the resulting offset is outside −2 to +2.

## Examples

Ready-made automations are in [`blueprints/automation/`](https://github.com/oraad/hijri_calendar/tree/main/blueprints/automation/). See [`blueprints/README.md`](https://github.com/oraad/hijri_calendar/blob/main/blueprints/README.md) for how to import them.

| Blueprint | Purpose |
|-----------|---------|
| [ramadan_mode.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/ramadan_mode.yaml) | Scene or notify when Ramadan starts |
| [eid_greeting.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/eid_greeting.yaml) | Notify on Eid al-Fitr or Eid al-Adha |
| [hijri_new_year.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/hijri_new_year.yaml) | Notify on 1 Muharram |
| [daily_hijri_date.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/daily_hijri_date.yaml) | Daily morning Hijri date notification |
| [iftar_reminder.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/iftar_reminder.yaml) | Reminder before sunset during Ramadan |
| [calibrate_offset_helper.yaml](https://github.com/oraad/hijri_calendar/blob/main/blueprints/automation/hijri_calendar/calibrate_offset_helper.yaml) | Adjust offset by −2..+2 via `calibrate_date` and notify |

### Template example

Display the localized Hijri date in a template sensor:

```yaml
template:
  - sensor:
      - name: Hijri date display
        state: "{{ state_attr('sensor.hijri_date', 'formatted') }}"
```

## Data updates

This integration does not poll the internet. A coordinator refreshes data:

- At **local midnight** every day (always).
- At **sunset** as well when **Day boundary** is set to *After sunset*. The reference time is compared with sunset to decide the Hijri day.

Changing **Day offset** in options reloads the integration automatically. Entity-specific timers may also refresh state at midnight or sunset.

## Known limitations

- Uses the **Umm al-Qura** calculated calendar; local moon-sighting may differ (use **Day offset**).
- Supported range: approximately 1924–2077 CE (1343–1500 AH). See [hijridate documentation](https://hijridate.readthedocs.io/).
- Sunset-based day boundary requires a valid Home Assistant location.
- Hijri month and day names in `sensor.hijri_date` attributes follow hijridate locales (`en`, `ar`, `bn`, `tr` only). Other integration languages show English month names in those attributes while UI strings remain localized.
- Eastern Arabic numerals (`formatted_eastern`) are used for integration language `ar` only.
- Observance and history Hijri dates are indicative; scholarly sources sometimes differ (for example Laylat al-Qadr or exact battle dates). The history calendar is educational, not a scholarly authority.
- Only one config entry is supported.
- Disclaimer: dates follow the official **Umm al-Qura** calculated calendar and may differ from dates announced by local authorities based on moon sighting. Use the **day offset** option to align with your community.

## Troubleshooting

<details>
<summary>Hijri date does not match my local announcement</summary>

**Symptom**: The Hijri date sensor or calendar differs from your mosque or country's announced date.

**Description**: Umm al-Qura is calculated, while many communities follow local moon sighting.

**Resolution**:

1. Call `hijri_calendar.calibrate_date` with the announced `hijri` date for today, or with `offset: 1` / `offset: -1` to nudge by a day.
2. Or use **Settings → Devices & services → Hijri Calendar → Configure → Day offset**, or `hijri_calendar.set_day_offset` for an absolute offset (−2 to +2).

</details>

<details>
<summary>date_out_of_range / outside the supported range</summary>

**Symptom**: Logs or UI show `date_out_of_range`.

**Description**: Umm al-Qura via hijridate supports roughly 1924–2077 CE (1343–1500 AH).

**Resolution**: Pick a date inside that range.

</details>

<details>
<summary>Sunset boundary does not work, or a repair issue appears</summary>

**Symptom**: With **Day boundary** set to *After sunset*, dates do not change at sunset, or **Settings → Repairs** shows a sunset warning.

**Description**: Home Assistant cannot compute sunset without a location, or sunset is undefined (for example in polar regions).

**Resolution**: Set **Settings → System → General → Location**. In polar regions, switch **Day boundary** to *Local midnight* via **Reconfigure**.

</details>

<details>
<summary>Calendar and sensors show different dates near sunset</summary>

**Symptom**: Around maghrib, a binary sensor has already flipped but the calendar grid for "today" still shows the previous Hijri day.

**Description**: Both use the same rules per Gregorian day; the calendar labels each calendar day at local midnight reference.

**Resolution**: For automations at the exact sunset transition, use the binary sensors and the holiday sensor.

</details>

## Removing the integration

1. Go to **Settings → Devices & services**.
2. Open **Hijri Calendar**.
3. Select the menu (⋮) → **Delete**.
4. Optionally remove the repository in the Marketplace (or HACS). If you installed manually, remove `custom_components/hijri_calendar` from your config folder. Then restart Home Assistant.

<!-- ha-marketplace:exclude-start -->
## Development

```bash
scripts/setup
scripts/lint
pytest tests
scripts/develop
```

### Integration quality scale

This integration is **self-assessed** against the Home Assistant [Integration Quality Scale](https://www.home-assistant.io/docs/quality_scale/) **Platinum** tier checklist; it has not been officially reviewed or graded by Home Assistant. Progress is tracked in [`quality_scale.yaml`](custom_components/hijri_calendar/quality_scale.yaml).

### Brand assets

Edit SVG masters in `custom_components/hijri_calendar/brand/source/`, then export PNGs for Home Assistant:

```bash
scripts/build-brand
```

Requires [resvg](https://github.com/Linebender/resvg/releases) on `PATH` (Windows: extract `resvg-win64.zip`). Commit the generated files in `brand/` (`icon.png`, `logo.png`, and dark / `@2x` variants).

### Releasing

Publish a **GitHub release** (not only a tag) so the [Release workflow](.github/workflows/release.yml) attaches `hijri_calendar.zip` for HACS. Bump `version` in `custom_components/hijri_calendar/manifest.json` on `dev`/`main` when preparing the release; the workflow also sets the version inside the zip from the release tag (without the leading `v`).

## License

MIT — see [LICENSE](LICENSE).
<!-- ha-marketplace:exclude-end -->
