import argparse
from datetime import datetime
import json
import os
from pathlib import Path
from typing import Any

from checks import build_checks
from config import DEFAULT_CONFIG_PATH, load_config

HISTORY_PATH = Path(__file__).resolve().parent / "history.json"
MAX_HISTORY = 50

STATUS_COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m",
}
RESET = "\033[0m"


def load_history(path: Path = HISTORY_PATH) -> list[dict[str, Any]]:
    """Load previous check runs from history.json."""
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_history(results: list[dict[str, str]], path: Path = HISTORY_PATH) -> None:
    """Append the current run's results and keep only the last 50 runs."""
    history = load_history(path)
    history.append(
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "results": results,
        }
    )
    history = history[-MAX_HISTORY:]
    with path.open("w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def print_summary(path: Path = HISTORY_PATH) -> None:
    """Read history.json and print how many times each check failed."""
    history = load_history(path)
    if not history:
        print("No history recorded yet.")
        return

    fail_counts: dict[str, int] = {}
    for entry in history:
        for res in entry.get("results", []):
            name = res.get("name", "Unknown")
            fail_counts.setdefault(name, 0)
            if res.get("status") == "FAIL":
                fail_counts[name] += 1

    print(f"Failure Summary (across {len(history)} recorded run(s)):")
    for name, count in fail_counts.items():
        print(f"  {name:<25} {count} FAIL(s)")


def run_checks(config_path: str | Path) -> int:
    """Load config, run all checks, print colored results, and save history."""
    cfg = load_config(config_path)
    checks = build_checks(cfg)

    results: list[dict[str, str]] = []
    has_failure = False

    for check in checks:
        res = check.run()
        results.append(res)
        status = res["status"]
        color = STATUS_COLORS.get(status, "")
        print(f"{color}[{status:<4}]{RESET} {res['name']}: {res['detail']}")
        if status == "FAIL":
            has_failure = True

    save_history(results)
    return 1 if has_failure else 0


def main() -> int:
    if os.name == "nt":
        os.system("")

    parser = argparse.ArgumentParser(description="System Health Monitor")
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG_PATH),
        help="Path to JSON configuration file",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print failure counts from history.json",
    )
    args = parser.parse_args()

    if args.summary:
        print_summary()
        return 0

    return run_checks(args.config)


if __name__ == "__main__":
    raise SystemExit(main())
