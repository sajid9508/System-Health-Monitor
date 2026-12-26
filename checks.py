"""Object-oriented system health checks for the System Monitoring Tool."""

import os
import shutil
import time

from monitor import folder_size, human_size

BYTES_PER_MB = 1024 * 1024
SECONDS_PER_DAY = 86400

CHECK_REGISTRY = []


def register_check(check_cls):
    """Register a Check subclass so it is created automatically by the factory."""
    if check_cls not in CHECK_REGISTRY:
        CHECK_REGISTRY.append(check_cls)
    return check_cls


def create_checks(config):
    """Instantiate all registered system and website checks using configuration."""
    from website_check import create_website_checks

    system_checks = [check_cls(config) for check_cls in CHECK_REGISTRY]
    website_checks = create_website_checks(config)
    return system_checks + website_checks


def _validate_directory(folder_path):
    """Return resolved path if folder exists and is readable; otherwise raise."""
    expanded = os.path.expanduser(folder_path)
    if not os.path.isabs(expanded):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        resolved = os.path.abspath(os.path.join(base_dir, expanded))
    else:
        resolved = os.path.abspath(expanded)
    if not os.path.exists(resolved):
        raise FileNotFoundError(f"Folder not found: '{folder_path}'")
    if not os.path.isdir(resolved):
        raise NotADirectoryError(f"Path is not a folder: '{folder_path}'")
    os.listdir(resolved)
    return resolved


class Check:
    """Base class for all system monitoring checks."""

    def __init__(self, name, config=None):
        self.name = name
        self.config = config or {}

    def run(self):
        """Execute the check and return a standard result dictionary."""
        raise NotImplementedError("Subclasses must implement run().")

    def build_result(self, status, detail):
        """Return a standardized check result dictionary."""
        return {
            "name": self.name,
            "status": status,
            "detail": detail,
        }


@register_check
class DiskSpaceCheck(Check):
    """Monitor free disk space percentage against configured thresholds."""

    def __init__(self, config, name="Disk Space"):
        super().__init__(name, config)

    def run(self):
        try:
            disk_path = self.config.get("disk_path", ".")
            resolved_path = _validate_directory(disk_path)
            usage = shutil.disk_usage(resolved_path)

            if usage.total <= 0:
                return self.build_result("FAIL", "Unable to determine total disk size.")

            free_percent = (usage.free / usage.total) * 100
            min_free_percent = self.config["min_free_percent"]
            disk_fail_percent = self.config["disk_fail_percent"]

            if free_percent <= disk_fail_percent:
                status = "FAIL"
            elif free_percent < min_free_percent:
                status = "WARN"
            else:
                status = "OK"

            detail = (
                f"{free_percent:.1f}% free "
                f"({human_size(usage.free)} of {human_size(usage.total)})"
            )
            return self.build_result(status, detail)
        except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
            return self.build_result("FAIL", str(exc))
        except Exception as exc:
            return self.build_result("FAIL", f"Unexpected error: {exc}")


@register_check
class FolderSizeCheck(Check):
    """Monitor combined size of configured folders in MB."""

    def __init__(self, config, name="Folder Size"):
        super().__init__(name, config)

    def run(self):
        try:
            watch_folders = self.config["watch_folders"]
            max_folder_mb = self.config["max_folder_mb"]
            warn_percent = self.config["folder_warn_percent"]
            warn_mb = max_folder_mb * (warn_percent / 100.0)

            total_bytes = 0
            seen_folders = set()

            for folder in watch_folders:
                resolved = _validate_directory(folder)
                if resolved in seen_folders:
                    continue
                seen_folders.add(resolved)
                # Reuse Week 1 folder_size() helper for recursive safe traversal.
                total_bytes += folder_size(resolved)

            total_mb = total_bytes / BYTES_PER_MB

            if total_mb >= max_folder_mb:
                status = "FAIL"
            elif total_mb >= warn_mb:
                status = "WARN"
            else:
                status = "OK"

            size_text = f"{total_mb:.2f} MB" if total_mb < 1 else f"{total_mb:.1f} MB"
            detail = (
                f"{size_text} / {max_folder_mb} MB limit "
                f"({len(seen_folders)} folder(s))"
            )
            return self.build_result(status, detail)
        except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
            return self.build_result("FAIL", str(exc))
        except Exception as exc:
            return self.build_result("FAIL", f"Unexpected error: {exc}")


@register_check
class LargeFileCheck(Check):
    """Scan configured folders for files exceeding large_file_mb."""

    def __init__(self, config, name="Large Files"):
        super().__init__(name, config)

    def run(self):
        try:
            watch_folders = self.config["watch_folders"]
            large_file_mb = self.config["large_file_mb"]
            max_large_files = self.config["max_large_files"]
            threshold_bytes = large_file_mb * BYTES_PER_MB

            large_count = 0
            seen_files = set()

            for folder in watch_folders:
                resolved = _validate_directory(folder)
                for root, _, files in os.walk(resolved, onerror=lambda _err: None):
                    for filename in files:
                        filepath = os.path.join(root, filename)
                        if os.path.islink(filepath):
                            continue
                        abs_file = os.path.abspath(filepath)
                        if abs_file in seen_files:
                            continue
                        seen_files.add(abs_file)
                        try:
                            if os.path.getsize(filepath) > threshold_bytes:
                                large_count += 1
                        except (FileNotFoundError, PermissionError, OSError):
                            continue

            if max_large_files == 0:
                status = "FAIL" if large_count > 0 else "OK"
            elif large_count >= max_large_files:
                status = "FAIL"
            elif large_count > 0:
                status = "WARN"
            else:
                status = "OK"

            noun = "file" if large_count == 1 else "files"
            detail = f"{large_count} {noun} found (>{large_file_mb} MB)"
            return self.build_result(status, detail)
        except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
            return self.build_result("FAIL", str(exc))
        except Exception as exc:
            return self.build_result("FAIL", f"Unexpected error: {exc}")


@register_check
class FileAgeCheck(Check):
    """Check whether a backup folder has files updated within max_file_age_days."""

    def __init__(self, config=None, backup_folder=None, max_age_days=None, name="File Age"):
        super().__init__(name, config)
        self.backup_folder = (
            backup_folder if backup_folder is not None else self.config.get("backup_folder", ".")
        )
        self.max_age_days = (
            max_age_days if max_age_days is not None else self.config.get("max_file_age_days", 7)
        )

    def run(self):
        try:
            resolved = _validate_directory(self.backup_folder)
            latest_mtime = None

            for root, _, files in os.walk(resolved, onerror=lambda _err: None):
                for filename in files:
                    filepath = os.path.join(root, filename)
                    if os.path.islink(filepath):
                        continue
                    try:
                        mtime = os.path.getmtime(filepath)
                    except (FileNotFoundError, PermissionError, OSError):
                        continue
                    if latest_mtime is None or mtime > latest_mtime:
                        latest_mtime = mtime

            if latest_mtime is None:
                return self.build_result(
                    "WARN",
                    f"No files found in '{self.backup_folder}' (within {self.max_age_days} day(s))",
                )

            age_days = max(0.0, (time.time() - latest_mtime) / SECONDS_PER_DAY)
            if age_days > self.max_age_days:
                return self.build_result(
                    "WARN",
                    f"No files updated within {self.max_age_days} day(s) "
                    f"(latest: {age_days:.1f} days ago)",
                )

            return self.build_result(
                "OK",
                f"Latest file updated {age_days:.1f} day(s) ago "
                f"(limit: {self.max_age_days} day(s))",
            )
        except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
            return self.build_result("FAIL", str(exc))
        except Exception as exc:
            return self.build_result("FAIL", f"Unexpected error: {exc}")
