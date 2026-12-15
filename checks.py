import os
import time
from typing import Any

import requests

from monitor import disk_usage, folder_size, human_size, largest_files


class Check:
    """Base class for all system health checks."""

    def __init__(self, name: str) -> None:
        self.name = name

    def result(self, status: str, detail: str) -> dict[str, str]:
        """Return a standardized check result dictionary."""
        return {"name": self.name, "status": status, "detail": detail}

    def run(self) -> dict[str, str]:
        """Execute the check and return {'name', 'status', 'detail'}."""
        raise NotImplementedError("Subclasses must implement run().")


def _resolve_folder(path: str) -> str:
    return os.path.abspath(os.path.expanduser(path))


class DiskSpaceCheck(Check):
    """Checks free disk percentage against warn/fail thresholds."""

    def __init__(
        self,
        path: str = ".",
        min_free_percent: float = 15.0,
        warn_free_percent: float | None = None,
    ) -> None:
        super().__init__(f"DiskSpace ({path})")
        self.path = path
        self.min_free_percent = min_free_percent
        self.warn_free_percent = (
            warn_free_percent if warn_free_percent is not None else min_free_percent * 1.5
        )

    def run(self) -> dict[str, str]:
        target = _resolve_folder(self.path)
        if not os.path.exists(target):
            return self.result("FAIL", f"Path '{target}' does not exist.")
        try:
            total_gb, used_gb, free_gb = disk_usage(target)
        except OSError as exc:
            return self.result("FAIL", f"Unable to read disk usage: {exc}")

        free_pct = (free_gb / total_gb * 100.0) if total_gb > 0 else 0.0
        detail = (
            f"{free_gb:.2f} GB free of {total_gb:.2f} GB ({free_pct:.1f}% free, "
            f"min {self.min_free_percent:.1f}%)"
        )

        if free_pct < self.min_free_percent:
            return self.result("FAIL", detail)
        if free_pct < self.warn_free_percent:
            return self.result("WARN", detail)
        return self.result("OK", detail)


class FolderSizeCheck(Check):
    """Checks whether a folder's total size exceeds configured MB thresholds."""

    def __init__(
        self,
        path: str,
        max_folder_mb: float = 500.0,
        warn_folder_mb: float | None = None,
    ) -> None:
        super().__init__(f"FolderSize ({path})")
        self.path = path
        self.max_folder_mb = max_folder_mb
        self.warn_folder_mb = (
            warn_folder_mb if warn_folder_mb is not None else max_folder_mb * 0.8
        )

    def run(self) -> dict[str, str]:
        target = _resolve_folder(self.path)
        if not os.path.isdir(target):
            return self.result("FAIL", f"Folder '{target}' does not exist.")

        size_bytes = folder_size(target)
        size_mb = size_bytes / (1024.0 * 1024.0)
        detail = f"{human_size(size_bytes)} ({size_mb:.2f} MB / max {self.max_folder_mb:.1f} MB)"

        if size_mb > self.max_folder_mb:
            return self.result("FAIL", detail)
        if size_mb > self.warn_folder_mb:
            return self.result("WARN", detail)
        return self.result("OK", detail)


class LargeFileCheck(Check):
    """Checks whether any file in a folder exceeds configured MB thresholds."""

    def __init__(
        self,
        path: str,
        max_file_mb: float = 500.0,
        warn_file_mb: float | None = None,
    ) -> None:
        super().__init__(f"LargeFile ({path})")
        self.path = path
        self.max_file_mb = max_file_mb
        self.warn_file_mb = (
            warn_file_mb if warn_file_mb is not None else max_file_mb * 0.8
        )

    def run(self) -> dict[str, str]:
        target = _resolve_folder(self.path)
        if not os.path.isdir(target):
            return self.result("FAIL", f"Folder '{target}' does not exist.")

        top = largest_files(target, 1)
        if not top:
            return self.result("OK", "No files found in folder.")

        size_bytes, filepath = top[0]
        size_mb = size_bytes / (1024.0 * 1024.0)
        filename = os.path.basename(filepath)
        detail = f"Largest: {filename} ({human_size(size_bytes)} / max {self.max_file_mb:.1f} MB)"

        if size_mb > self.max_file_mb:
            return self.result("FAIL", detail)
        if size_mb > self.warn_file_mb:
            return self.result("WARN", detail)
        return self.result("OK", detail)


class FileAgeCheck(Check):
    """Warns if a backup folder has no files newer than max_age_days."""

    def __init__(self, path: str, max_age_days: float = 7.0) -> None:
        super().__init__(f"FileAge ({path})")
        self.path = path
        self.max_age_days = max_age_days

    def run(self) -> dict[str, str]:
        target = _resolve_folder(self.path)
        if not os.path.isdir(target):
            return self.result("FAIL", f"Backup folder '{target}' does not exist.")

        newest_mtime: float | None = None
        for root, _, files in os.walk(target):
            for name in files:
                filepath = os.path.join(root, name)
                try:
                    mtime = os.path.getmtime(filepath)
                except OSError:
                    continue
                if newest_mtime is None or mtime > newest_mtime:
                    newest_mtime = mtime

        if newest_mtime is None:
            return self.result("WARN", f"No files found in '{target}'.")

        age_days = (time.time() - newest_mtime) / 86400.0
        detail = f"Newest file is {age_days:.1f} days old (limit {self.max_age_days:.1f} days)"
        if age_days > self.max_age_days:
            return self.result("WARN", detail)
        return self.result("OK", detail)


class WebsiteCheck(Check):
    """Checks website availability, response time, HTTP status, and expected text."""

    def __init__(
        self,
        url: str,
        timeout: float = 5.0,
        slow_ms: float = 1500.0,
        expected_text: str = "",
    ) -> None:
        super().__init__(f"Website ({url})")
        self.url = url
        self.timeout = timeout
        self.slow_ms = slow_ms
        self.expected_text = expected_text
        self.last_record: dict[str, Any] | None = None

    def _record(self, status_code: str | int, response_ms: str | float, status: str) -> None:
        self.last_record = {
            "url": self.url,
            "status_code": status_code,
            "response_ms": response_ms,
            "status": status,
        }

    def run(self) -> dict[str, str]:
        start = time.perf_counter()
        try:
            resp = requests.get(self.url, timeout=self.timeout)
        except requests.exceptions.Timeout:
            self._record("", "", "FAIL")
            return self.result("FAIL", f"Timed out after {self.timeout:.1f}s")
        except requests.exceptions.ConnectionError as exc:
            self._record("", "", "FAIL")
            return self.result("FAIL", f"Connection error: {exc}")
        except requests.exceptions.RequestException as exc:
            self._record("", "", "FAIL")
            return self.result("FAIL", f"Request failed: {exc}")

        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)

        if not (200 <= resp.status_code < 300):
            self._record(resp.status_code, elapsed_ms, "FAIL")
            return self.result("FAIL", f"HTTP {resp.status_code} ({elapsed_ms:.0f} ms)")

        if self.expected_text and self.expected_text.lower() not in resp.text.lower():
            self._record(resp.status_code, elapsed_ms, "FAIL")
            return self.result(
                "FAIL",
                f"HTTP {resp.status_code} ({elapsed_ms:.0f} ms) - missing expected text '{self.expected_text}'",
            )

        if elapsed_ms > self.slow_ms:
            self._record(resp.status_code, elapsed_ms, "WARN")
            return self.result(
                "WARN",
                f"HTTP {resp.status_code} ({elapsed_ms:.0f} ms > {self.slow_ms:.0f} ms slow)",
            )

        self._record(resp.status_code, elapsed_ms, "OK")
        return self.result("OK", f"HTTP {resp.status_code} ({elapsed_ms:.0f} ms)")


def build_checks(cfg: dict[str, Any]) -> list[Check]:
    """Build the list of Check instances from the loaded configuration."""
    folders = cfg.get("folders", ["."])
    primary_path = folders[0] if folders else "."

    checks: list[Check] = [
        DiskSpaceCheck(
            path=primary_path,
            min_free_percent=float(cfg.get("min_free_percent", 15.0)),
            warn_free_percent=cfg.get("warn_free_percent"),
        )
    ]

    max_folder_mb = float(cfg.get("max_folder_mb", 500.0))
    warn_folder_mb = cfg.get("warn_folder_mb")
    max_file_mb = float(cfg.get("max_file_mb", 500.0))
    warn_file_mb = cfg.get("warn_file_mb")

    for folder in folders:
        checks.append(
            FolderSizeCheck(
                path=folder,
                max_folder_mb=max_folder_mb,
                warn_folder_mb=warn_folder_mb,
            )
        )
        checks.append(
            LargeFileCheck(
                path=folder,
                max_file_mb=max_file_mb,
                warn_file_mb=warn_file_mb,
            )
        )

    backup_folder = cfg.get("backup_folder")
    if backup_folder:
        checks.append(
            FileAgeCheck(
                path=backup_folder,
                max_age_days=float(cfg.get("max_backup_age_days", 7.0)),
            )
        )

    timeout_sec = float(cfg.get("website_timeout_sec", 5.0))
    slow_ms = float(cfg.get("slow_response_ms", 1500.0))
    for site in cfg.get("sites", []):
        if isinstance(site, str):
            url, expected = site, ""
        elif isinstance(site, dict) and site.get("url"):
            url = str(site["url"])
            expected = str(site.get("expected_text", ""))
        else:
            continue
        checks.append(
            WebsiteCheck(
                url=url,
                timeout=timeout_sec,
                slow_ms=slow_ms,
                expected_text=expected,
            )
        )

    return checks
