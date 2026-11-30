# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Optional `BLUETTI_USERNAME` / `BLUETTI_PASSWORD` (per station `BLUETTI_<ID>_USERNAME` /
  `_PASSWORD`): when there is no refresh token or BLUETTI stops accepting it, the bot signs
  in again by itself, so `login` is no longer needed. A rejected password is not retried
  until restart.
- `BLUETTI_LAST_ALIVE_FALLBACK` (on by default): when `deviceStates` reports 0 W for grid input
  and AC load, the powers are read from `getDeviceLastAlive`, the BLUETTI app's endpoint. Since
  2026-11-28 the cloud reports 0 W there while the app shows live values. Stale data (the same
  timestamp for over 5 minutes) and errors fall back to `deviceStates`.
- `/stats` sends a chart: hours without power per day and how often each hour of the
  day is out. The summary is the caption; if the chart can't be drawn, the text report is
  sent as before.
- The warning before a planned outage reminds to switch off the heater, the boiler and
  other power-hungry appliances.
- Several warnings before a planned outage: `SCHEDULE_WARN_MINUTES=60,15`.
- Outage schedule per station (`BLUETTI_<ID>_SCHEDULE_PROVIDER`, `_REGION`, `_GROUP`,
  `_WARN_MINUTES`; Helm:
  `stations.<id>.schedule`), for stations in different places. Each defaults to the global
  `SCHEDULE_*`; schedule messages name the stations when there are several schedules.
- High load alert on battery, e.g. a heater left on when the power went out (`HIGH_LOAD_W`,
  default 1000 W; once per outage, after `DEBOUNCE_POLLS` polls). `HIGH_LOAD_MINUTES` sets how
  long the load must stay high first, e.g. 4 minutes to ignore a kettle.
  `HIGH_LOAD_REPEAT_MINUTES` reminds again every so many minutes while the load is still high.
- `/status` shows outage statistics for the last 7 days: number of outages, total time
  without power (and the share of time with power), longest outage.
- `/stats [days]`: outage statistics (default 30 days) with a breakdown by day and by hour.
- Weekly summary every Monday at 09:00, compared with the previous week (`WEEKLY_SUMMARY`).
- "Battery charged" message after an outage (`FULL_CHARGE_SOC`, default 100 %).
- Planned outage schedule from Yasno or outage-data-ua (`SCHEDULE_PROVIDER`, `SCHEDULE_REGION`,
  `SCHEDULE_GROUP`): `/schedule`, a warning before a planned outage, messages when a schedule
  is published or changed, "on the schedule" / "not on the schedule" when the power goes out.
- PostgreSQL as an alternative to SQLite (`DATABASE_URL`, optionally `DATABASE_USERNAME` /
  `DATABASE_PASSWORD`; `postgres` extra, included in the Docker image). The Helm chart accepts
  them as secrets and has its own README.
- Several stations with their own BLUETTI logins, e.g. on different accounts
  (`BLUETTI_STATIONS=home,cottage` and `BLUETTI_<ID>_NAME`, `_REFRESH_TOKEN`, `_GATEWAY`,
  `_DEVICE_SNS` per station; `login --station <id>`, `make login STATION=<id>`). An expired
  login of one station is reported by name and does not stop the others. The Helm chart takes
  them as a `stations` map (`name`, `gateway`, `deviceSns`, `refreshToken` per station).
- Grafana dashboard (`charts/bluetti-grid-bot/dashboards`); Helm: `metrics.dashboard.enabled`
  creates a ConfigMap for the Grafana sidecar.
- Metrics: start of the current grid state, last data per station, battery runtime and time to
  full, AC / DC output and ECO mode, expired logins.

### Changed
- `/status` shows "Grid input: charging (full in ≈ …)" instead of "0 W" when the station
  is charging but the cloud reports the grid input as 0 W.
- `/status` shows the outlet load as "under 70 W" instead of "0 W" during an outage: the
  station reports small loads as 0 W.
- A cloud answer with SOC 0 % and every power reading at 0 is the cloud's placeholder,
  not a reading: it counts as "no data" (even with `online` 1), so a long stretch of it
  ends in "station offline" after `OFFLINE_GRACE_SECONDS`. Such answers caused false
  "battery at 0 %", "power is back" and "AC output off" alerts.
- With `NOTIFY_STARTUP=false`, a restart during an outage that was already reported is
  silent too. "Bot started on battery" is still sent when the outage began while the bot
  was down.
- `LOW_SOC_THRESHOLDS` defaults to `50,25` (was `30,15`).
- Metrics of a station without data disappear after `max(3 × POLL_INTERVAL_SECONDS, 300)` s
  instead of keeping their last value, also after a restart.
- Station metrics have a new label `station_id`, so stations with the same name stay apart.
  Counters start at 0, so `increase()` sees the first event.

### Fixed
- "Power is back" was missed while the station charged with its grid input reported as
  0 W: a time-to-full estimate (`ChgFullTime`) now counts as charging, so the grid is back.
- `ats` mode: a small load that the station reports as 0 W no longer counts as "power is back"
  during an outage. Below 98 % SOC the outage ends only when the station starts charging.
- The runtime estimate is hidden while the station has none (it reports 5994 minutes, shown
  as "4 d 3 h"). The same goes for the runtime and time to full metrics.

## [0.1.0] - 2026-11-20

### Added
- Grid lost / restored notifications from a BLUETTI station via the BLUETTI cloud, with
  three detection modes (`ats`, `passthrough`, `grid_input`) and debouncing.
- Low battery (once per threshold per outage), AC output off, station offline / back online
  alerts; time windows when a change happened while the station was offline.
- `/status`, `/history [n]`, `/help`; Ukrainian and English messages.
- `login` (interactive OAuth), `check` (one poll with the detector's decision) and `run` commands.
- Refresh token rotation persisted in SQLite; gateway auto-detection and caching; automatic
  rebinding of stations that return no data.
- `/healthz`, `/readyz`, Prometheus `/metrics`.
- Multi-arch Docker image (amd64, arm64), Docker Compose file, Helm chart.
