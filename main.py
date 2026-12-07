"""Main entry point for the configurable System Monitoring Tool."""

import argparse
from datetime import datetime
import json
import os
import sys

from checks import create_checks
from config import ConfigError, load_config

MAX_HISTORY_RUNS = 50

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"

STATUS_COLORS = {
    "OK": GREEN,
    "WARN": YELLOW,
    "FAIL": RED,
}


def enable_windows_ansi():
    """Enable ANSI escape colour support on Windows terminals."""
    if os.name == "nt":
        os.system("")


def get_history_path():
    """Return the path to history.json inside the project directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "history.json")


def load_history(history_path):
    """Load saved monitoring runs from history.json safely."""
    if not os.path.exists(history_path):
        return []

    try:
        with open(history_path, "r", encoding="utf-8") as file:
            content = file.read().strip()
            if not content:
                return []
            data = json.loads(content)
    except json.JSONDecodeError:
        print(
            f"{YELLOW}[WARN] history.json is corrupted. Starting with empty history.{RESET}"
        )
        return []
    except OSError as exc:
        print(
            f"{YELLOW}[WARN] Could not read history.json ({exc}). Starting fresh.{RESET}"
        )
        return []

    if not isinstance(data, list):
        print(
            f"{YELLOW}[WARN] history.json format was invalid. Starting with empty history.{RESET}"
        )
        return []

    return data


def save_run_to_history(history_path, results):
    """Append the latest run to history.json, keeping at most 50 runs."""
    history = load_history(history_path)
    last_id = max(
        (
            entry.get("run_id", 0)
            for entry in history
            if isinstance(entry, dict) and isinstance(entry.get("run_id"), int)
        ),
        default=0,
    )

    new_entry = {
        "run_id": last_id + 1,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
    }
    history.append(new_entry)

    # Trim oldest runs when the history limit is exceeded.
    if len(history) > MAX_HISTORY_RUNS:
        history = history[-MAX_HISTORY_RUNS:]

    with open(history_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)


def format_status_line(result):
    """Format one check result with its corresponding ANSI status colour."""
    status = result.get("status", "FAIL")
    name = result.get("name", "Unknown Check")
    detail = result.get("detail", "")
    color = STATUS_COLORS.get(status, RESET)
    return f"{color}[{status}]{RESET} {name}: {detail}"


def run_monitoring():
    """Load config, run all registered checks, display results, and save history."""
    try:
        config = load_config()
    except ConfigError as exc:
        print("=" * 40)
        print("       SYSTEM MONITORING TOOL")
        print("=" * 40)
        print()
        print(f"{RED}[FAIL] Configuration Error: {exc}{RESET}")
        print()
        print("=" * 40)
        return 1

    checks = create_checks(config)
    results = []

    print("=" * 40)
    print("       SYSTEM MONITORING TOOL")
    print("=" * 40)
    print()

    for check in checks:
        try:
            result = check.run()
        except Exception as exc:
            result = {
                "name": getattr(check, "name", check.__class__.__name__),
                "status": "FAIL",
                "detail": f"Check failed unexpectedly: {exc}",
            }
        results.append(result)
        print(format_status_line(result))

    print()
    history_path = get_history_path()
    try:
        save_run_to_history(history_path, results)
    except OSError as exc:
        print(f"{YELLOW}[WARN] Could not save history.json: {exc}{RESET}")

    print("=" * 40)
    print("Monitoring completed successfully!")
    print("=" * 40)
    return 0


def show_summary():
    """Display total FAIL counts per check across all saved runs in history.json."""
    history_path = get_history_path()
    history = load_history(history_path)

    failure_counts = {}
    valid_runs = 0

    for run in history:
        if not isinstance(run, dict):
            continue
        run_results = run.get("results")
        if not isinstance(run_results, list):
            continue
        valid_runs += 1
        for item in run_results:
            if not isinstance(item, dict):
                continue
            name = item.get("name")
            if not name:
                continue
            failure_counts.setdefault(name, 0)
            if item.get("status") == "FAIL":
                failure_counts[name] += 1

    print("=" * 40)
    print("         MONITORING SUMMARY")
    print("=" * 40)
    print()

    if valid_runs == 0:
        print("No monitoring runs recorded yet.")
    else:
        for name, count in failure_counts.items():
            noun = "failure" if count == 1 else "failures"
            print(f"{name}: {count} {noun}")

    print()
    print(f"Total Monitoring Runs: {valid_runs}")
    print()
    print("=" * 40)
    return 0


def parse_args(argv=None):
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Configurable OOP System Monitoring Tool"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show total failure counts across all saved monitoring runs.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    """CLI entry point."""
    enable_windows_ansi()
    args = parse_args(argv)
    if args.summary:
        return show_summary()
    return run_monitoring()


if __name__ == "__main__":
    sys.exit(main())
