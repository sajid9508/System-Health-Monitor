"""Automated pytest suite for PySentinel (Week 4)."""

from unittest.mock import MagicMock

import requests

from alerts import AlertManager
from dashboard import generate_html_dashboard
import main
from website_check import WebsiteCheck, calculate_uptime_stats, save_uptime_csv


def test_alert_threshold_triggers_only_on_second_consecutive_failure(tmp_path):
    """First failure does not alert; second consecutive failure triggers ALERT once."""
    log_file = tmp_path / "alerts.log"
    manager = AlertManager(log_path=str(log_file), threshold=2)

    failing = [{"name": "Website (https://example.com)", "status": "FAIL", "detail": "Timeout"}]

    # First consecutive failure -> no alert
    events_1 = manager.process_results(failing, timestamp="2026-12-18 21:00:00")
    assert events_1 == []
    assert not log_file.exists()

    # Second consecutive failure -> ALERT
    events_2 = manager.process_results(failing, timestamp="2026-12-18 21:01:00")
    assert len(events_2) == 1
    assert events_2[0]["type"] == "ALERT"
    assert "failed 2 consecutive times" in events_2[0]["message"]
    assert log_file.exists()

    # Third consecutive failure -> no duplicate alert
    events_3 = manager.process_results(failing, timestamp="2026-12-18 21:02:00")
    assert events_3 == []


def test_recovery_logic_emits_recovered_and_resets_counter(tmp_path):
    """Recovering to OK emits RECOVERED and resets the consecutive failure counter."""
    log_file = tmp_path / "alerts.log"
    manager = AlertManager(log_path=str(log_file), threshold=2)

    fail_result = [{"name": "Website (https://api.example)", "status": "FAIL", "detail": "500"}]
    ok_result = [{"name": "Website (https://api.example)", "status": "OK", "detail": "200"}]

    # Trigger alert (2 consecutive failures)
    assert manager.process_results(fail_result, timestamp="2026-12-18 21:00:00") == []
    assert len(manager.process_results(fail_result, timestamp="2026-12-18 21:01:00")) == 1

    # Recover to OK -> RECOVERED message and counter reset
    recovery_events = manager.process_results(ok_result, timestamp="2026-12-18 21:02:00")
    assert len(recovery_events) == 1
    assert recovery_events[0]["type"] == "RECOVERED"
    assert "working again" in recovery_events[0]["message"]
    assert manager.failure_counts["Website (https://api.example)"] == 0

    # A single new failure after recovery must not alert immediately
    assert manager.process_results(fail_result, timestamp="2026-12-18 21:03:00") == []


def test_uptime_report_calculations_with_temp_csv(tmp_path):
    """Verify uptime percentage and average latency calculations on temporary CSV."""
    csv_path = tmp_path / "uptime.csv"

    # Missing CSV returns empty list safely
    assert calculate_uptime_stats(str(csv_path)) == []

    batch_1 = [
        {"url": "https://site-a.test", "status_code": 200, "response_time_ms": 100.0, "status": "OK", "error": None},
        {"url": "https://site-b.test", "status_code": None, "response_time_ms": None, "status": "FAIL", "error": "Timeout"},
    ]
    batch_2 = [
        {"url": "https://site-a.test", "status_code": 200, "response_time_ms": 300.0, "status": "OK", "error": None},
        {"url": "https://site-b.test", "status_code": 200, "response_time_ms": 2400.0, "status": "WARN", "error": "Slow"},
    ]
    save_uptime_csv(str(csv_path), batch_1, "2026-12-18 21:00:00")
    save_uptime_csv(str(csv_path), batch_2, "2026-12-18 21:01:00")

    stats = {item["url"]: item for item in calculate_uptime_stats(str(csv_path))}

    assert stats["https://site-a.test"]["total"] == 2
    assert stats["https://site-a.test"]["success"] == 2
    assert stats["https://site-a.test"]["failed"] == 0
    assert stats["https://site-a.test"]["uptime_pct"] == 100.0
    assert stats["https://site-a.test"]["avg_response_ms"] == 200.0

    assert stats["https://site-b.test"]["total"] == 2
    assert stats["https://site-b.test"]["success"] == 1
    assert stats["https://site-b.test"]["failed"] == 1
    assert stats["https://site-b.test"]["uptime_pct"] == 50.0
    assert stats["https://site-b.test"]["avg_response_ms"] == 2400.0


def test_website_monitoring_mocked_success_and_errors(monkeypatch):
    """Verify WebsiteCheck handles mocked 200 OK, ConnectionError, and Timeout safely."""
    mock_ok = MagicMock()
    mock_ok.status_code = 200
    mock_ok.text = "Welcome to Python"

    monkeypatch.setattr("website_check.requests.get", lambda *args, **kwargs: mock_ok)
    perf_values = iter([0.0, 0.12, 1.0, 2.0])
    monkeypatch.setattr("website_check.time.perf_counter", lambda: next(perf_values))

    res_ok = WebsiteCheck("https://www.python.org", expected_word="Python").run()
    assert res_ok["status"] == "OK"
    assert res_ok["status_code"] == 200
    assert res_ok["response_time_ms"] == 120.0

    def raise_conn_error(*args, **kwargs):
        raise requests.exceptions.ConnectionError("DNS resolution failed")

    monkeypatch.setattr("website_check.requests.get", raise_conn_error)
    res_conn = WebsiteCheck("https://offline.test").run()
    assert res_conn["status"] == "FAIL"
    assert res_conn["status_code"] is None
    assert "Connection error" in res_conn["detail"]

    def raise_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout("Read timed out")

    monkeypatch.setattr("website_check.requests.get", raise_timeout)
    res_timeout = WebsiteCheck("https://timeout.test").run()
    assert res_timeout["status"] == "FAIL"
    assert res_timeout["status_code"] is None
    assert "timed out" in res_timeout["detail"].lower()


def test_html_dashboard_generation(tmp_path):
    """Verify status.html is generated with summary counts, badges, and meta refresh."""
    html_path = tmp_path / "status.html"
    sample_results = [
        {"name": "Disk Space", "status": "OK", "detail": "80% free"},
        {"name": "Website (https://slow.test)", "status": "WARN", "response_time_ms": 2350.0, "detail": "Slow"},
        {"name": "Website (https://down.test)", "status": "FAIL", "response_time_ms": None, "detail": "Timeout"},
    ]

    generate_html_dashboard(sample_results, "2026-12-18 21:10:00", str(html_path), refresh_seconds=30)
    content = html_path.read_text(encoding="utf-8")

    assert "PySentinel System Monitor" in content
    assert '<meta http-equiv="refresh" content="30">' in content
    assert "2026-12-18 21:10:00" in content
    assert "2350.0 ms" in content
    assert "badge-ok" in content and "badge-warn" in content and "badge-fail" in content


def test_watch_mode_handles_keyboard_interrupt_gracefully(monkeypatch, capsys):
    """Verify watch mode catches Ctrl+C cleanly without a traceback."""
    monkeypatch.setattr(main, "run_monitoring", lambda **kwargs: 0)

    def raise_interrupt(_seconds):
        raise KeyboardInterrupt()

    monkeypatch.setattr(main.time, "sleep", raise_interrupt)
    exit_code = main.run_watch(interval=5)
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Goodbye!" in captured.out
