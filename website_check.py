"""Website uptime monitoring, CSV logging, and reporting using requests."""

import csv
import os
import time

import requests

from checks import Check

REQUEST_TIMEOUT_SECONDS = 5
SLOW_RESPONSE_MS = 2000.0
CSV_HEADERS = [
    "Timestamp",
    "URL",
    "HTTP Status Code",
    "Response Time (ms)",
    "Status",
    "Details",
]


class WebsiteCheck(Check):
    """Check website availability, status code, response time, and optional keyword."""

    def __init__(
        self,
        url,
        expected_word=None,
        timeout=REQUEST_TIMEOUT_SECONDS,
        slow_threshold_ms=SLOW_RESPONSE_MS,
        config=None,
    ):
        super().__init__(name=f"Website ({url})", config=config)
        self.url = url.strip()
        self.expected_word = expected_word
        self.timeout = timeout
        self.slow_threshold_ms = slow_threshold_ms

    def _build_website_result(self, status, detail, status_code=None, response_time_ms=None, error=None):
        """Return a standardized result dictionary with website-specific metadata."""
        result = self.build_result(status, detail)
        result.update(
            {
                "url": self.url,
                "status_code": status_code,
                "response_time_ms": response_time_ms,
                "error": error,
            }
        )
        return result

    def run(self):
        """Send an HTTP GET request and evaluate status, latency, and optional content."""
        headers = {"User-Agent": "PySentinel-SystemHealthMonitor/1.0"}
        start_time = time.perf_counter()

        try:
            response = requests.get(self.url, timeout=self.timeout, headers=headers)
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 1)
            status_code = response.status_code

            if 200 <= status_code < 300:
                if self.expected_word and self.expected_word not in response.text:
                    reason = f"Missing expected word '{self.expected_word}'"
                    return self._build_website_result(
                        status="FAIL",
                        detail=f"HTTP {status_code} | {elapsed_ms:.1f} ms | {reason}",
                        status_code=status_code,
                        response_time_ms=elapsed_ms,
                        error=reason,
                    )

                if elapsed_ms > self.slow_threshold_ms:
                    reason = f"Slow response (>{self.slow_threshold_ms:.0f} ms)"
                    return self._build_website_result(
                        status="WARN",
                        detail=f"HTTP {status_code} | {elapsed_ms:.1f} ms | {reason}",
                        status_code=status_code,
                        response_time_ms=elapsed_ms,
                        error=reason,
                    )

                return self._build_website_result(
                    status="OK",
                    detail=f"HTTP {status_code} | {elapsed_ms:.1f} ms",
                    status_code=status_code,
                    response_time_ms=elapsed_ms,
                    error=None,
                )

            reason = f"HTTP {status_code} error"
            return self._build_website_result(
                status="FAIL",
                detail=f"HTTP {status_code} | {elapsed_ms:.1f} ms | {reason}",
                status_code=status_code,
                response_time_ms=elapsed_ms,
                error=reason,
            )

        except requests.exceptions.Timeout:
            reason = f"Request timed out after {self.timeout}s"
            return self._build_website_result(
                status="FAIL",
                detail=f"HTTP N/A | N/A | {reason}",
                status_code=None,
                response_time_ms=None,
                error=reason,
            )
        except requests.exceptions.ConnectionError:
            reason = "Connection error (unreachable or DNS lookup failed)"
            return self._build_website_result(
                status="FAIL",
                detail=f"HTTP N/A | N/A | {reason}",
                status_code=None,
                response_time_ms=None,
                error=reason,
            )
        except requests.exceptions.RequestException as exc:
            reason = f"Request failed: {exc}"
            return self._build_website_result(
                status="FAIL",
                detail=f"HTTP N/A | N/A | {reason}",
                status_code=None,
                response_time_ms=None,
                error=reason,
            )


def create_website_checks(config):
    """Build WebsiteCheck instances from the 'sites' list in configuration."""
    checks = []
    for entry in config.get("sites", []):
        if isinstance(entry, str):
            checks.append(WebsiteCheck(url=entry, config=config))
        elif isinstance(entry, dict):
            checks.append(
                WebsiteCheck(
                    url=entry["url"],
                    expected_word=entry.get("expected_word"),
                    config=config,
                )
            )
    return checks


def save_uptime_csv(csv_path, results, timestamp):
    """Append website check results to uptime.csv, writing headers on first creation."""
    website_results = [item for item in results if isinstance(item, dict) and "url" in item]
    if not website_results:
        return

    file_exists = os.path.exists(csv_path)
    needs_header = (not file_exists) or (os.path.getsize(csv_path) == 0)

    with open(csv_path, "a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if needs_header:
            writer.writerow(CSV_HEADERS)

        for item in website_results:
            status_code = item.get("status_code")
            response_ms = item.get("response_time_ms")
            details = item.get("error") or "OK"
            writer.writerow(
                [
                    timestamp,
                    item.get("url", ""),
                    status_code if status_code is not None else "N/A",
                    f"{response_ms:.1f}" if isinstance(response_ms, (int, float)) else "N/A",
                    item.get("status", "FAIL"),
                    details,
                ]
            )


def calculate_uptime_stats(csv_path):
    """Read uptime.csv and compute per-site totals, uptime %, and average latency."""
    if not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0:
        return []

    grouped = {}
    try:
        with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            if not reader.fieldnames:
                return []

            for row in reader:
                url = (row.get("URL") or "").strip()
                status = (row.get("Status") or "").strip().upper()
                if not url or not status:
                    continue

                stats = grouped.setdefault(
                    url,
                    {"url": url, "total": 0, "success": 0, "failed": 0, "latencies": []},
                )
                stats["total"] += 1
                if status in ("OK", "WARN"):
                    stats["success"] += 1
                else:
                    stats["failed"] += 1

                raw_ms = (row.get("Response Time (ms)") or "").strip()
                if raw_ms and raw_ms.upper() != "N/A":
                    try:
                        stats["latencies"].append(float(raw_ms))
                    except ValueError:
                        pass
    except OSError:
        return []

    report_rows = []
    for stats in grouped.values():
        total = stats["total"]
        success = stats["success"]
        failed = stats["failed"]
        uptime_pct = (success / total) * 100 if total > 0 else 0.0
        latencies = stats["latencies"]
        avg_ms = sum(latencies) / len(latencies) if latencies else None

        report_rows.append(
            {
                "url": stats["url"],
                "total": total,
                "success": success,
                "failed": failed,
                "uptime_pct": uptime_pct,
                "avg_response_ms": avg_ms,
            }
        )

    return report_rows
