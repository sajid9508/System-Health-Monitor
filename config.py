"""Configuration loader and validator for the System Monitoring Tool."""

import json
import os


class ConfigError(Exception):
    """Raised when the configuration file is missing, invalid, or malformed."""


def _is_number(value):
    """Return True for int/float values, excluding booleans."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_range(config, key, min_val=None, max_val=None, allow_equal_min=True):
    """Validate that a numeric config key exists and sits within expected bounds."""
    if key not in config:
        raise ConfigError(f"Missing required setting '{key}' in configuration.")

    value = config[key]
    if not _is_number(value):
        raise ConfigError(f"Setting '{key}' must be a number, got {type(value).__name__}.")

    if min_val is not None:
        if allow_equal_min and value < min_val:
            raise ConfigError(f"Setting '{key}' must be >= {min_val}, got {value}.")
        if not allow_equal_min and value <= min_val:
            raise ConfigError(f"Setting '{key}' must be > {min_val}, got {value}.")

    if max_val is not None and value > max_val:
        raise ConfigError(f"Setting '{key}' must be <= {max_val}, got {value}.")


def validate_config(config):
    """Validate configuration structure and threshold values."""
    if not isinstance(config, dict):
        raise ConfigError("Configuration root must be a JSON object (dictionary).")

    _validate_range(config, "min_free_percent", min_val=0, max_val=100)
    _validate_range(config, "disk_fail_percent", min_val=0, max_val=100)
    if config["disk_fail_percent"] > config["min_free_percent"]:
        raise ConfigError(
            "'disk_fail_percent' cannot be greater than 'min_free_percent'."
        )

    _validate_range(config, "max_folder_mb", min_val=0, allow_equal_min=False)
    _validate_range(config, "folder_warn_percent", min_val=0, max_val=100)
    _validate_range(config, "large_file_mb", min_val=0, allow_equal_min=False)
    _validate_range(config, "max_large_files", min_val=0)

    watch_folders = config.get("watch_folders")
    if (
        not isinstance(watch_folders, list)
        or not watch_folders
        or not all(isinstance(item, str) and item.strip() for item in watch_folders)
    ):
        raise ConfigError("'watch_folders' must be a non-empty list of folder paths.")

    # Optional settings (with beginner-friendly defaults)
    config.setdefault("disk_path", ".")
    if not isinstance(config["disk_path"], str) or not config["disk_path"].strip():
        raise ConfigError("'disk_path' must be a non-empty folder path string.")

    if "backup_folder" in config:
        if not isinstance(config["backup_folder"], str) or not config["backup_folder"].strip():
            raise ConfigError("'backup_folder' must be a non-empty folder path string.")
    else:
        config["backup_folder"] = watch_folders[0]

    config.setdefault("max_file_age_days", 7)
    _validate_range(config, "max_file_age_days", min_val=0, allow_equal_min=False)

    config.setdefault("sites", [])
    if not isinstance(config["sites"], list):
        raise ConfigError("'sites' must be a list of URLs or site objects.")
    for entry in config["sites"]:
        if isinstance(entry, str):
            if not entry.strip():
                raise ConfigError("Entries in 'sites' cannot be empty strings.")
        elif isinstance(entry, dict):
            url = entry.get("url")
            if not isinstance(url, str) or not url.strip():
                raise ConfigError("Each site object in 'sites' must have a non-empty 'url'.")
            expected_word = entry.get("expected_word")
            if expected_word is not None and not isinstance(expected_word, str):
                raise ConfigError("'expected_word' in 'sites' must be a string.")
        else:
            raise ConfigError(
                "Each entry in 'sites' must be a URL string or a dictionary with 'url'."
            )

    return config


def load_config(config_path=None):
    """Load, parse, and validate config.json, returning a Python dictionary."""
    if config_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(base_dir, "config.json")

    if not os.path.exists(config_path):
        raise ConfigError(
            f"Configuration file not found: '{config_path}'. "
            "Please create config.json before running the monitor."
        )

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"Invalid JSON syntax in '{config_path}' (line {exc.lineno}, column {exc.colno}): {exc.msg}"
        ) from exc
    except PermissionError as exc:
        raise ConfigError(f"Permission denied reading '{config_path}'.") from exc
    except OSError as exc:
        raise ConfigError(f"Unable to read '{config_path}': {exc}") from exc

    return validate_config(data)
