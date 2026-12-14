# Health Monitor

A lightweight Python CLI tool for system health monitoring—covering disk space, folder sizes, largest files, and backup file freshness—built using only the Python standard library.

## Project Structure

- `main.py` — Runs configured checks, prints ANSI-colored `OK` / `WARN` / `FAIL` results, logs up to 50 runs in `history.json`, and supports `--summary`.
- `checks.py` — Defines the `Check` base class and subclasses (`DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, `FileAgeCheck`), plus `build_checks(cfg)`.
- `config.py` — Loads monitoring thresholds and watched folders from `config.json`.
- `config.json` — JSON configuration for thresholds and watched paths.
- `monitor.py` — Week 1 standalone interactive script and shared helper functions (`disk_usage`, `folder_size`, `largest_files`, `human_size`).
- `history.json` — Stores the last 50 check runs (auto-created on first run).

## Requirements

- Python 3.10+ (standard library only: `argparse`, `datetime`, `heapq`, `json`, `os`, `pathlib`, `shutil`, `time`)

## Configuration (`config.json`)

Edit `config.json` to adjust thresholds or watched folders without modifying any Python code:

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
  "max_backup_age_days": 7
}
```

## Usage

### Run all configured health checks

```bash
python main.py
```

Example output:

```text
[OK  ] DiskSpace (.): 232.28 GB free of 475.62 GB (48.8% free, min 15.0%)
[OK  ] FolderSize (.): 68.4 KB (0.07 MB / max 500.0 MB)
[OK  ] LargeFile (.): Largest: checks.cpython-311.pyc (11.8 KB / max 500.0 MB)
[OK  ] FileAge (.): Newest file is 0.0 days old (limit 7.0 days)
```

You can also pass a custom config file:

```bash
python main.py --config path/to/config.json
```

### View failure summary

Reads `history.json` (up to the last 50 runs) and prints how many times each check failed:

```bash
python main.py --summary
```

Example output:

```text
Failure Summary (across 1 recorded run(s)):
  DiskSpace (.)             0 FAIL(s)
  FolderSize (.)            0 FAIL(s)
  LargeFile (.)             0 FAIL(s)
  FileAge (.)               0 FAIL(s)
```

### Week 1 standalone interactive report

```bash
python monitor.py
```

Prompts for a folder path (or Enter for the current folder), prints disk space, folder size, and the top 5 largest files, and appends a one-line summary to `health_log.txt`.
