# Main collection on a travelling laptop

**Status 3 December 2026: the main collection is finished** (window 1 12.11.–26.11., of which 23.–26.11. excluded; window 2 28.11.–02.12.2026, 1,152 of 1,152 slots) and the collector job is paused; all raw data is on the analysis Mac (`docs/COLLECTION_LOG.md`). The rest of this page describes how the collection was run and stays valid for a new collection.

**Status 12 November 2026 (historical): the main collection is running** on the old MacBook Pro at Matteo's home (`scripts/collection_mac.sh`), every 5 minutes from 12.11. 19:30 to 26.11. 19:30 Europe/Zurich. The bounding box was enlarged on the first evening to 45.6–48.2 °N, 5.2–10.6 °E. Details and reasons: `DECISIONS.md` («Main collection» and «Bounding box enlarged»). The Windows collector stays off.

The technical pilot passed and was stopped on 1 October at 15:56:57 Europe/Zurich. The original pilot task is disabled and preserved.

**Change on 22 October 2026 (ADS-B category):** snapshot requests now send `extended=1`, so OpenSky returns 18 instead of 17 fields per state vector; field 18 is the ADS-B emitter `category`. Each successful manifest entry logs `category_present`, the share of vectors with 18 fields. Raw responses are still saved unchanged and nothing is filtered during collection; `prepare.py` reads old 17-field pilot files with an empty `category`. A first manual check returned 167 vectors, all with 18 fields, but 162 reported category 0 (no information), so the ADS-B category serves as a cross-check, not as the aircraft category itself. **Before Start (or Resume), the collection laptop must run `git switch main` and `git pull origin main`**; the scheduled task calls `src/collect.py` from this folder, and no new packages are needed.

## Commands

From this project folder, inspect status:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/collection.ps1 -Action Status
```

To start, choose a **future** timestamp with the correct timezone offset and a duration in days. The following date is only an example, not a group decision:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/collection.ps1 -Action Start -StartAt "2026-10-03T09:00:00+02:00" -Days 14
```

Pause and resume the same window:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/collection.ps1 -Action Pause
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/collection.ps1 -Action Resume
```

Pause disables and stops only `AircraftProject-MainCollection`; data are preserved. Resume registers the next tick five minutes ahead (or at the original future start if later), keeping the original deadline. It does not extend the end date or recover missed observations. An expired window needs a new chosen Start/duration. Prior task configurations and control events are retained under `data/raw/schedules/` and `data/raw/collection_control.jsonl`. No second collector is started if the main task is already enabled, and Start refuses an enabled pilot.

## Sleep, shutdown, internet and battery

The inspected pilot task used `InteractiveToken`, `IgnoreNew` overlapping instances, a two-minute execution limit, battery starts allowed, and no stopping merely because battery power began. `StartWhenAvailable` and `WakeToRun` were false/default. Task Scheduler's operational event history was disabled, so the pilot report infers scheduled runs from timestamps aligned to expected slots rather than claiming a complete event-history record.

Main collection also runs at limited privileges in your signed-in session, allows battery runs, ignores overlapping instances, limits each run to two minutes and does **not** wake the laptop. Normal sleep, power plans, lid behavior and shutdown settings are unchanged. When asleep or shut down, no observations are collected. After reboot, sign in; the task cannot run in an absent interactive session. A locked signed-in session can still run tasks.

Main collection sets `StartWhenAvailable=true` with an explicit end boundary to support delayed starts after missed triggers. [Microsoft documents](https://learn.microsoft.com/en-us/windows/win32/taskschd/tasksettings-startwhenavailable) that such runs can be queued with a default delay of ten minutes. A delayed invocation fetches the current state only; it does not recreate historical snapshots. A recent-request guard suppresses extra requests inside the five-minute cadence, allowing ten seconds of scheduler jitter. An end guard suppresses a late queued invocation after the chosen deadline.

After travel/reboot, inspect Status and the manifest. If you deliberately paused the task, run Resume; reboot does not reverse a deliberate pause. If the task is enabled, give the next eligible tick time to run and inspect the manifest; do not create another task. Resume after a deliberate Pause provides a fresh bounded trigger if needed. Actual sleep/reboot behavior has not been simulated on your laptop; verify the first few runs after travel.

If the laptop is awake but internet is unavailable, the request fails, a credential-free failure entry is written, and the next scheduled tick tries again. HTTP 429 instead creates a persisted cooldown honoring the supplied deadline; no usable header means a one-day pause. No catch-up loop attempts to fill the gap. On battery, the five-minute task still runs while the system is awake; travel downtime counts as missing observations. More calendar days do not necessarily mean more observed hours, and travelling between IPs must not be used to bypass limits.

## Daily monitoring and methods

```powershell
Get-Content data/raw/manifest.jsonl -Tail 5
.venv\Scripts\python.exe src/prepare.py
.venv\Scripts\python.exe src/pilot_report.py
```

Preparation rebuilds the database; raw collection alone does not update it. The pilot report's `scheduled_coverage.csv` is specific to the stopped pilot window. Its all-local-data tables and `sampling_intervals.csv` grow if main collection adds files. For main EDA, use the acquisition-log hourly plot in notebook 01 and inspect actual timestamp gaps and control events; dates with one response are not complete days.

Successful responses, failed requests, deferred requests and intervals with no invocation are different. A successful empty response describes OpenSky's available reports at that instant. Downtime is missing data, never zero traffic. Keep five-minute sampling and report coverage by local hour/day so travel-related missingness is visible. If travel repeatedly removes important hours, extend the chosen collection after review or nominate another single stable collector; do not run competing machines.

`scripts/start_pilot.ps1` is preserved as the historical pilot setup utility; do not use it to resume the main study.

## Collecting on a Mac (`scripts/collection_mac.sh`)

Added 11 November 2026. The Mac script is the counterpart of `collection.ps1` with the same actions and the same files (`data/raw/main_schedule.json`, `data/raw/collection_control.jsonl`, `data/raw/schedules/`). It registers a per-user launchd agent (`ch.zhaw.aircraftproject.maincollection`) that runs `src/collect.py snapshot --scheduled --until-utc …` every five minutes at :00, :05, … . Ticks before the chosen start are skipped; `--until-utc` stops after the deadline; the recency guard in `collect.py` suppresses extra requests after the Mac wakes up. Python comes from the project `.venv` (`.venv/bin/python`).

```bash
chmod +x scripts/collection_mac.sh          # once, if Git did not keep the flag
scripts/collection_mac.sh status
scripts/collection_mac.sh start --start-at 2026-11-12T09:00:00+01:00 --days 14   # example only
scripts/collection_mac.sh pause
scripts/collection_mac.sh resume
```

Like on Windows, the Mac is **not** woken up: sleep, closed lid on battery, logout or shutdown mean missing observations. A locked screen is fine. To keep it collecting, leave the Mac open and on power and enable *System Settings → Battery → Options → Prevent automatic sleeping on power adapter when the display is off* (or run `caffeinate -s` in a Terminal while collecting). Output is logged to `data/raw/logs/collector_mac.log`. Daily check: `scripts/collection_mac.sh status` and `tail -n 5 data/raw/manifest.jsonl`.

## Switching the collector between Windows and Mac

There is always **one** live `data/raw` folder and **one** active collector. The folder travels with the collector, so no datasets ever need to be merged:

1. On the current computer: `Pause` (Windows) or `pause` (Mac), and check Status says it is no longer running.
2. Copy the whole `data/raw` folder to the other computer (ZIP via USB stick or the restricted OneDrive folder), replacing its `data/raw`. Keep the ZIP until the next export.
3. On the other computer: `git pull`, then `Resume` / `resume`. The original deadline in `main_schedule.json` is kept; `start` refuses to open a new window while the old one is still valid.
4. Note the handover (time, from → to) in `docs/DECISIONS.md` or the group chat. The gap between pause and resume is missing data, not zero traffic, and is visible in the manifest and control log.

Never resume on the second computer before the first one is paused.

## Current main collection (from 12 November 2026, two windows since 28 November 2026)

| Item | Value |
|---|---|
| Device | Old MacBook Pro (A1502), macOS Monterey 12.7.6, user `Sammler`, automatic login, FileVault off, no system sleep on power **and battery** since 28.11. (`pmset -a sleep 0 disksleep 0 standby 0 powernap 0 autorestart 1`; before: `pmset -c sleep 0`, see «Lessons learned» below), display off after 10 min |
| Repository on the collector | `~/Developer/Data-Analytics-Aviation`, branch `matteo/Data-Analytics-Aviation` (same collector code as `main`) |
| Windows | **Window 1:** 12.11.2026 18:30 → 26.11.2026 18:30 UTC (schedule `data/raw/main_schedule_fenster1.json`), of which 23.11. 08:00 → 26.11. 18:30 UTC is excluded. **Window 2:** 28.11.2026 15:00 → 02.12.2026 15:00 UTC (`data/raw/main_schedule.json`). Every 5 minutes, anonymous, `extended=1`. Both windows and the excluded period are in `config.json` (`collection_windows`, `excluded_periods`) |
| Bounding box | 45.6–48.2 °N, 5.2–10.6 °E from the switch on 12.11. (before: 45.7–48.0 °N, 5.8–10.6 °E) |
| Expected volume | 288 snapshots per day; window 1: 3,042 valid slots after the exclusion (about 10.5 days), window 2: 1,152 slots (4 days) |
| Monitoring | Matteo, daily; finished 02.12.2026 15:00 UTC, job paused 03.12.2026 |

Daily check from another Mac in the same home network (the collector has *Remote Login* enabled for the user `Sammler`; the `.local` name does not resolve in this network, so use the IP address and update it if the router assigns a new one):

```bash
ssh sammler@<collector-ip> "cd ~/Developer/Data-Analytics-Aviation && scripts/collection_mac.sh status"
```

Good: `ENABLED`, the last manifest entry is a `snapshot` with `success` and at most 5–10 minutes old (times are UTC). Several `failure` entries in a row: send the last lines of `data/raw/manifest.jsonl` and `data/raw/logs/collector_mac.log` to the group.

Changing the collector code or `config.json` during the collection always follows the same order, so there is never a second collector and the deadline stays the same:

```bash
cd ~/Developer/Data-Analytics-Aviation
scripts/collection_mac.sh pause
git pull --ff-only
scripts/collection_mac.sh resume
scripts/collection_mac.sh status
```

### Lessons learned: power outage and DarkWake (23–28 November 2026)

**What happened.** On 23.11. at 07:58 UTC the house fuse tripped. The collector ran on battery and, because only `pmset -c sleep 0` (power adapter) was set, went into idle sleep («Idle Sleep … Using Batt»). When power returned at 08:03 UTC it woke only into **DarkWake**, a maintenance half-sleep that `pmset sleep 0` does not end, and fell asleep again repeatedly. Until the end of window 1 the launchd agent ran only in short wake phases: about one snapshot every two hours plus roughly one dense hour each evening (about 18:00–18:50 UTC). Last regular snapshot: 23.11. 07:55:00 UTC; first irregular one: 08:03:48 UTC.

**Why it matters.** Such snapshots are not missing at random: they cluster at the same hours of the day. Mixing them with the regular days would over-weight those hours, so the whole period 23.11. 08:00 → 26.11. 18:30 UTC is excluded in `prepare.py` (`excluded_periods`, counted in `snapshot_bbox_audit` and `integration_audit`) and counted as excluded time, not as a gap, in `src/presentation_figures.py`. Decision: `docs/DECISIONS.md`, «Two collection windows, sleep period excluded».

**How to detect it.** A total count can look fine while single days are thin. Check the **successful snapshots per UTC day** (288 expected), not only the total. `scripts/collection_mac.sh status` now warns when `pmset -g log` shows «Entering Sleep» in the last 24 hours. «Using Batt» in the same log means the Mac is on battery.

**How it was fixed (28.11.).** `sudo pmset -a sleep 0 disksleep 0 standby 0 powernap 0 autorestart 1` (`-a` = all power sources) and `caffeinate -u -t 5` to force a full wake (FullWake 14:21:50 UTC). `scripts/setup_sammler_mac.sh` now sets the same values. Window 2 was then started as a second, separate schedule.

### Copying the current data to an analysis Mac (read-only)

Added 12 November 2026. The collector is only read, never changed. In a normal Terminal of the analysis Mac (VS Code's terminal may lack the macOS permission «Local Network» and then reports `No route to host`):

```bash
cd ~/Developer/ZHAW/data_analytics/LN/Data-Analytics-Aviation
rsync -a sammler@<collector-ip>:Developer/Data-Analytics-Aviation/data/raw/ data/raw/
python src/prepare.py
```

`rsync -a` without `--delete` adds new snapshots and replaces `manifest.jsonl` with the collector's copy. Files that exist only locally (the pinned aircraft metadata CSV, wind files) stay, but their manifest lines are gone; the metadata file remains pinned by path and SHA-256 in `config.json` (see `METADATA.md`). Wind for the main collection is fetched after the collection ends (#22). Before the first copy, move an older local `data/raw` aside (e.g. `data/raw_backup_YYYY-MM-DD`, ignored by Git) instead of merging different datasets.

**Warning – `rsync` overwrites the local manifest (learned 3 December 2026).** The collector's `manifest.jsonl` replaces the local one, so manifest lines that exist only on the analysis Mac are lost, for example the `weather` entries written by `src/weather.py`. Wind files stay on disk, but without their manifest lines `weather.py fetch` would download those days again. Either copy the manifest aside first (`cp data/raw/manifest.jsonl data/raw/manifest_local_before_rsync.jsonl`) and append its non-snapshot lines (`weather`, `airports`) to the new manifest afterwards, or fetch the wind only after the transfer. Never edit the `snapshot` lines. After the merge, check that no snapshot line appears twice.
