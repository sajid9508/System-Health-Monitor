"""Main entry point for the configurable System Monitoring Tool."""

import argparse
from datetime import datetime
import json
import os
import sys
import time

from alerts import AlertManager
from checks import create_checks
from config import ConfigError, load_config
from dashboard import generate_html_dashboard
from website_check import calculate_uptime_stats, save_uptime_csv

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


def get_uptime_csv_path():
    """Return the path to uptime.csv inside the project directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "uptime.csv")


def get_alerts_log_path():
    """Return the path to alerts.log inside the project directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "alerts.log")


def get_dashboard_path():
    """Return the path to status.html inside the project directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "status.html")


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


def run_monitoring(alert_manager=None, refresh_seconds=60):
    """Load config, run all registered checks, display results, and save outputs."""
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
    run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if alert_manager is not None:
        try:
            events = alert_manager.process_results(results, timestamp=run_timestamp)
        except OSError as exc:
            print(f"{YELLOW}[WARN] Could not write alerts.log: {exc}{RESET}")
            events = []
        for event in events:
            color = RED if event["type"] == "ALERT" else GREEN
            print(f"{color}{event['message']}{RESET}")
        if events:
            print()

    history_results = [
        {
            "name": item.get("name", "Unknown Check"),
            "status": item.get("status", "FAIL"),
            "detail": item.get("detail", ""),
        }
        for item in results
    ]
    history_path = get_history_path()
    try:
        save_run_to_history(history_path, history_results)
    except OSError as exc:
        print(f"{YELLOW}[WARN] Could not save history.json: {exc}{RESET}")

    csv_path = get_uptime_csv_path()
    try:
        save_uptime_csv(csv_path, results, run_timestamp)
    except OSError as exc:
        print(f"{YELLOW}[WARN] Could not save uptime.csv: {exc}{RESET}")

    dashboard_path = get_dashboard_path()
    try:
        generate_html_dashboard(
            results,
            run_timestamp,
            dashboard_path,
            refresh_seconds=refresh_seconds,
        )
    except OSError as exc:
        print(f"{YELLOW}[WARN] Could not generate status.html: {exc}{RESET}")

    print("=" * 40)
    print("Monitoring completed successfully!")
    print("=" * 40)
    return 0


def run_watch(interval=60, max_rounds=None):
    """Run monitoring repeatedly at a fixed interval until interrupted."""
    if interval <= 0:
        print(f"{RED}[FAIL] Watch interval must be greater than 0 seconds.{RESET}")
        return 1

    alert_manager = AlertManager(log_path=get_alerts_log_path(), threshold=2)
    round_number = 0

    print(f"Starting scheduled monitoring every {interval} second(s). Press Ctrl+C to stop.")
    try:
        while True:
            round_number += 1
            print(f"\n--- Monitoring Round #{round_number} ---")
            run_monitoring(alert_manager=alert_manager, refresh_seconds=interval)

            if max_rounds is not None and round_number >= max_rounds:
                break

            print(f"Waiting {interval} second(s) before next round... (Ctrl+C to stop)")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user. Goodbye!")
        return 0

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


def show_uptime_report():
    """Read uptime.csv and print a formatted website uptime report table."""
    csv_path = get_uptime_csv_path()
    rows = calculate_uptime_stats(csv_path)

    print("=" * 82)
    print("                          WEBSITE UPTIME REPORT")
    print("=" * 82)
    print()

    if not rows:
        print("No website uptime data found. Run 'python main.py' first.")
        print()
        print("=" * 82)
        return 0

    url_width = max(25, min(42, max(len(r["url"]) for r in rows) + 2))
    header = (
        f"{'URL':<{url_width}} "
        f"{'Checks':>6} "
        f"{'Success':>7} "
        f"{'Failed':>6} "
        f"{'Uptime %':>9} "
        f"{'Avg Latency':>12}"
    )
    print(header)
    print("-" * len(header))

    for row in rows:
        url_display = row["url"]
        if len(url_display) > url_width - 1:
            url_display = url_display[: url_width - 4] + "..."
        avg_text = (
            f"{row['avg_response_ms']:.1f} ms"
            if row["avg_response_ms"] is not None
            else "N/A"
        )
        print(
            f"{url_display:<{url_width}} "
            f"{row['total']:>6} "
            f"{row['success']:>7} "
            f"{row['failed']:>6} "
            f"{row['uptime_pct']:>8.1f}% "
            f"{avg_text:>12}"
        )

    print()
    print("=" * 82)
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
    parser.add_argument(
        "--uptime-report",
        action="store_true",
        help="Display website uptime statistics from uptime.csv.",
    )

    subparsers = parser.add_subparsers(dest="command")
    watch_parser = subparsers.add_parser(
        "watch",
        help="Run monitoring repeatedly on a fixed schedule.",
    )
    watch_parser.add_argument(
        "--every",
        type=int,
        default=60,
        help="Seconds to wait between monitoring rounds (default: 60).",
    )
    return parser.parse_args(argv)


def main(argv=None):
    """CLI entry point."""
    enable_windows_ansi()
    args = parse_args(argv)
    if args.command == "watch":
        return run_watch(interval=args.every)
    if args.summary:
        return show_summary()
    if args.uptime_report:
        return show_uptime_report()
    return run_monitoring()


if __name__ == "__main__":
    sys.exit(main())
