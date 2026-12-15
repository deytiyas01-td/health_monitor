# Health Monitor

A Python CLI tool for monitoring local system health (disk space, folder sizes, large files, backup file freshness) and website availability/latency.

## Project Structure

- `main.py` — Runs all configured system and website checks, prints ANSI-colored `OK` / `WARN` / `FAIL` results, logs up to 50 runs in `history.json`, appends website checks to `uptime.csv`, and provides `--summary` and `--report`.
- `checks.py` — Defines the `Check` base class and subclasses (`DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, `FileAgeCheck`, `WebsiteCheck`), plus `build_checks(cfg)`.
- `config.py` — Loads monitoring thresholds, watched folders, and sites from `config.json`.
- `config.json` — JSON configuration for thresholds, folders, and websites to monitor.
- `monitor.py` — Week 1 standalone interactive script and shared helper functions (`disk_usage`, `folder_size`, `largest_files`, `human_size`).
- `requirements.txt` — Third-party dependencies (`requests`).
- `history.json` — Stores the last 50 check runs (auto-created on first run).
- `uptime.csv` — Logs website check results (`timestamp`, `url`, `status_code`, `response_ms`, `status`).

## Setup

Install dependencies (Python 3.10+):

```bash
pip install -r requirements.txt
```

## Configuration (`config.json`)

Edit `config.json` to adjust thresholds, watched folders, or monitored websites without modifying any Python code:

```json
{
  "min_free_percent": 15.0,
  "warn_free_percent": 25.0,
  "max_folder_mb": 500.0,
  "warn_folder_mb": 250.0,
  "max_file_mb": 500.0,
  "warn_file_mb": 100.0,
  "folders": [
    "."
  ],
  "backup_folder": ".",
  "max_backup_age_days": 7,
  "website_timeout_sec": 5,
  "slow_response_ms": 1500,
  "sites": [
    {
      "url": "https://example.com",
      "expected_text": "Example"
    }
  ]
}
```

Each entry in `sites` can be a URL string or an object with `url` and `expected_text` (to catch pages that return HTTP 200 but show an error page).

## Usage

### Run all system and website checks

```bash
python main.py
```

Example output:

```text
[OK  ] DiskSpace (.): 222.83 GB free of 475.62 GB (46.9% free, min 15.0%)
[OK  ] FolderSize (.): 98.3 KB (0.10 MB / max 500.0 MB)
[OK  ] LargeFile (.): Largest: checks.cpython-311.pyc (16.8 KB / max 500.0 MB)
[OK  ] FileAge (.): Newest file is 0.0 days old (limit 7.0 days)
[OK  ] Website (https://example.com): HTTP 200 (1045 ms)
[FAIL] Website (https://this-site-does-not-exist-99999.example): Connection error: ...
```

You can also pass a custom config file:

```bash
python main.py --config path/to/config.json
```

### View failure summary (`history.json`)

Prints how many times each check failed across the last 50 runs:

```bash
python main.py --summary
```

### View website uptime report (`uptime.csv`)

Prints the uptime percentage and average response time for each monitored site:

```bash
python main.py --report
```

### Week 1 standalone interactive report

```bash
python monitor.py
```

Prompts for a folder path (or Enter for the current folder), prints disk space, folder size, and the top 5 largest files, and appends a one-line summary to `health_log.txt`.
