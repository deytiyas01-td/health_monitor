# Health Monitor

A lightweight Python CLI tool that generates a quick computer health report—covering disk space, folder size, and the top 5 largest files—and appends a one-line summary to a persistent log file. Built using only the Python standard library.

## Features

- **Disk Usage Overview**: Reports total, used, and free disk space in GB alongside the free space percentage (`shutil.disk_usage`).
- **Recursive Folder Size**: Calculates the total size of all files within any target directory (`os.walk`).
- **Top 5 Largest Files**: Identifies and ranks the 5 largest files in the scanned directory using `heapq.nlargest`.
- **Human-Readable Units**: Automatically formats raw byte counts into `B`, `KB`, `MB`, `GB`, or `TB`.
- **Persistent Health Log**: Appends a timestamped summary line to `health_log.txt` on every successful run without overwriting previous entries.
- **Graceful Error Handling**: Handles missing paths, non-directory paths, and restricted/unreadable files without crashing.

## Requirements

- Python 3.10+ (uses only standard library modules: `datetime`, `heapq`, `os`, `shutil`)

## Usage

Run the script from your terminal:

```bash
python monitor.py
```

When prompted, enter a folder path to scan, or press **Enter** to scan the current working directory:

```text
Enter folder to scan (press Enter for current folder): ~/Downloads
```

### Sample Output

```text
=== Computer Health Report ===
Timestamp : 2026-12-14 12:45:21
Folder    : C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor
Disk Space: 240.77 GB used / 475.62 GB total (234.85 GB free, 49.4%)
Folder Size: 9.9 KB

Top 5 Largest Files:
  1.     6.5 KB  C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor\__pycache__\monitor.cpython-311.pyc
  2.     3.3 KB  C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor\monitor.py
  3.      121 B  C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor\health_log.txt

Summary appended to C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor\health_log.txt
```

### Log Format (`health_log.txt`)

Each valid run appends one line in the following format:

```text
2026-12-14 12:45:21 | Free Disk: 49.4% | Folder (C:\Users\TIYAS DEY\.gemini\antigravity\scratch\health-monitor): 9.9 KB
```

## Functions

- `disk_usage(path: str) -> tuple[float, float, float]`: Returns `(total, used, free)` disk space in GB.
- `folder_size(path: str) -> int`: Returns the total size in bytes of all files under `path`.
- `largest_files(path: str, n: int = 5) -> list[tuple[int, str]]`: Returns the `n` largest files as `(size, filepath)` tuples, largest first.
- `human_size(num_bytes: int) -> str`: Converts a byte count into a human-readable string (e.g., `5242880` -> `5.0 MB`).
