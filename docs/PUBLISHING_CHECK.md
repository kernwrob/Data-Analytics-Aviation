# Publishing check

Checked on 28.11.2026 (CC-6, issues #24 and #51). The repository `kernwrob/Data-Analytics-Aviation` is already
public, so this check looks at the **whole Git history of all branches** (38 commits: 30 regular, 8 merges), not only
the current files. **Nothing was rewritten.** Values found are masked here on purpose: this report is public too.

## How it was checked

1. `gitleaks` 8.30.1: `gitleaks git --log-opts="--all" --redact` over all branches. It scanned 28 commits (about
   0.86 MB); the remaining commits have no scannable text diff.
2. A pattern search over every added line of `git log -p --all -m` for e-mail addresses, private paths
   (`/Users/…`, `/home/…`, `C:\Users\…`), private IP addresses, words like password / secret / token / api key with
   a value, known token formats (GitHub, AWS, Slack, private keys) and database URLs with a password.
3. The author and committer e-mail addresses of every commit (`git log --all --format`).
4. Every file path that ever existed in the history, compared with the ignore rules for data and outputs.
5. Every version of the four notebooks in the history: number of stored cell outputs.

## Findings

| # | Finding | Where | Risk | Recommendation |
|---|---|---|---|---|
| 1 | gitleaks: **no leaks found** | all branches | – | Keep `.env` out of Git (already ignored) and run gitleaks again before the final submission |
| 2 | **Personal e-mail addresses in the commit metadata**: a private Gmail address (37 commits) and a ZHAW student address (1 commit) as author/committer | commit headers, not file contents | Low to medium: visible to anyone who clones the repository; cannot be removed without rewriting history | Each member sets the GitHub no-reply address for future commits: `git config user.email "<id>+<login>@users.noreply.github.com"` and, on GitHub, *Settings → Emails → Keep my email addresses private*. Do not rewrite history |
| 3 | **Private IP address of the collector Mac** (`192.168.…`) in documentation | `docs/COLLECTION.md`, `docs/COLLECTION_LOG.md`, `docs/SETUP_MACBOOK.md`, `docs/REVIEW_2026-11-15.md` (added or changed in 4 commits) | Low: an address inside a home network, not reachable from the internet; with the user name `sammler` it tells an attacker on the same network where SSH runs | Done on 4 Dec 2026: replaced by `<collector-ip>` in the current files (the file list in the column to the left names the four files). The old address remains in the git history, which is not rewritten |
| 4 | `.DS_Store` (macOS Finder metadata, 8 KB) | added in `1956797` (11.11.2026), removed in `056d923`; now ignored by `.gitignore` | Very low: contains only Finder window settings and file names of one folder | None |
| 5 | Database URL with a password | `tests/test_postgres_mirror.py` | None: a made-up value in a test of the redaction function (`redact` must hide it) | None |
| 6 | `client_secret` / `token` assignments | `src/collect.py` (one commit) | None: values come from environment variables (`OPENSKY_CLIENT_SECRET`) or the OAuth response at run time | None |
| 7 | Private paths (`/Users/…`, `C:\Users\…`) | – | Not found | – |
| 8 | Data, outputs, exports, SQLite, `.env`, logs | – | Not found in any commit: `data/raw/`, `data/processed/`, `outputs/`, `exports/`, `*.sqlite`, `*.db`, `.env`, `*.log` are ignored. Tracked on purpose: `data/reference/typecode_category.csv` (own typecode table) and `.env.example` (no values) | – |
| 9 | Notebook outputs | – | No version of any notebook in the history contains cell outputs, so no aircraft identifiers, maps or tables of raw positions are public | Keep clearing outputs before every commit |
| 10 | Aircraft identifiers in the docs | `docs/RESULTS_PRELIMINARY.md` mentions the prefix `4b44xx` | Very low: a partial prefix shared by many Swiss registrations, no single aircraft | Avoid full `icao24` values in public files (`docs/SHARING.md`) |

**Conclusion:** no credential, token or data file was found in the history. The only personal data are the
commit e-mail addresses (finding 2) and the home-network IP of the collector (finding 3). Neither needs a history
rewrite; both can be avoided for the future.

## License proposal (decision: repository owner and group)

**Update 29.12.2026:** decided, MIT for the code (`LICENSE`), not for the data; see `docs/DECISIONS.md`. The text below is the proposal as written before the decision.

| Part | Proposal | Reason |
|---|---|---|
| Code (`src/`, `tests/`, `scripts/`, notebooks) | **MIT License** | Short, widely understood, allows reuse with attribution; fits a public student project |
| Documentation and figures | Optional **CC BY 4.0** | Reuse with attribution; or simply covered by the MIT notice |
| Data | **No license from us** | The raw data are not in the repository; OpenSky data are under the OpenSky terms of use (non-profit research and education, restricted redistribution), the aircraft metadata has no license (`docs/SHARING.md`) |

A `LICENSE` file is **not** added yet: the repository owner decides with the group. With MIT, the file holds the
standard MIT text with «Copyright (c) 2026 Kevin, Matteo, Robin» (full names as the group prefers).

## Data sources and terms

The section «Data sources and terms» was added to `README.md` (sources only, no decision). It names OpenSky
(terms of use, citation Schäfer et al. 2014), the OpenSky aircraft database (no license), OurAirports (public
domain) and Open-Meteo (CC BY 4.0, attribution required).

## Note 4.12.2026: export package

A review found that `data/raw/schedules/*.plist` (copied into the Moodle package) contain the collector's home folder. These files are not in Git. `src/export_data.py` now replaces the home folder with `<collector-home>` in the copies and scans every text file of the package for private paths (`/Users/<name>`, `C:\Users\<name>`) and database credentials before it writes the archive; a hit stops the export.
