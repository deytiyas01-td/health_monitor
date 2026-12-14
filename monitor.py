from datetime import datetime
import heapq
import os
import shutil


def human_size(num_bytes: int) -> str:
    """Convert a byte count into a human-readable string (e.g., 5242880 -> '5.0 MB')."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def disk_usage(path: str) -> tuple[float, float, float]:
    """Return (total, used, free) disk space in GB for the filesystem containing path."""
    usage = shutil.disk_usage(path)
    gb = 1024**3
    return usage.total / gb, usage.used / gb, usage.free / gb


def folder_size(path: str) -> int:
    """Return the total size in bytes of all files under path using os.walk."""
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            filepath = os.path.join(root, name)
            try:
                total += os.path.getsize(filepath)
            except OSError:
                continue
    return total


def largest_files(path: str, n: int = 5) -> list[tuple[int, str]]:
    """Return the n largest files under path as (size, filepath) tuples, largest first."""
    def iter_files():
        for root, _, files in os.walk(path):
            for name in files:
                filepath = os.path.join(root, name)
                try:
                    yield (os.path.getsize(filepath), filepath)
                except OSError:
                    continue

    return heapq.nlargest(n, iter_files(), key=lambda item: item[0])


def main() -> None:
    user_input = input("Enter folder to scan (press Enter for current folder): ").strip()
    target = os.path.abspath(os.path.expanduser(user_input)) if user_input else os.getcwd()

    if not os.path.exists(target):
        print(f"Sorry, the folder '{target}' does not exist.")
        return
    if not os.path.isdir(target):
        print(f"Sorry, '{target}' is not a folder.")
        return

    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    try:
        total_gb, used_gb, free_gb = disk_usage(target)
    except OSError as exc:
        print(f"Unable to read disk usage for '{target}': {exc}")
        return
    free_pct = (free_gb / total_gb * 100.0) if total_gb > 0 else 0.0
    scanned_bytes = folder_size(target)
    top_files = largest_files(target, 5)

    print("\n=== Computer Health Report ===")
    print(f"Timestamp : {timestamp}")
    print(f"Folder    : {target}")
    print(f"Disk Space: {used_gb:.2f} GB used / {total_gb:.2f} GB total ({free_gb:.2f} GB free, {free_pct:.1f}%)")
    print(f"Folder Size: {human_size(scanned_bytes)}")
    print("\nTop 5 Largest Files:")
    if not top_files:
        print("  (No files found)")
    else:
        for idx, (size, filepath) in enumerate(top_files, start=1):
            print(f"  {idx}. {human_size(size):>10}  {filepath}")

    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "health_log.txt")
    log_line = f"{timestamp} | Free Disk: {free_pct:.1f}% | Folder ({target}): {human_size(scanned_bytes)}\n"
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write(log_line)

    print(f"\nSummary appended to {log_path}")


if __name__ == "__main__":
    main()
