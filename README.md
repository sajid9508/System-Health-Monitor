# PySentinel – System Health & Website Uptime Monitor

## 1. Project Introduction

**PySentinel** (`System-Health-Monitor`) is a modular Python monitoring suite built across Weeks 1–4 of the SkillMe Remote Internship. It monitors local system health (disk space, folder sizes, large files, and file freshness), checks website uptime and response latency, triggers smart consecutive-failure alerts with recovery tracking, generates a responsive HTML status dashboard (`status.html`), and includes an automated `pytest` test suite.

## 2. Features (Week 1 to Week 4)

### Week 1: System Monitoring (`monitor.py`)
- Monitors disk space (`shutil.disk_usage()`), recursive folder size (`os.walk()`), top 5 largest files, and file extension counts.
- Formats byte sizes into readable units (`B`, `KB`, `MB`, `GB`, `TB`) and logs runs to `health_log.txt`.

### Week 2: Configurable OOP Checks (`checks.py`, `config.py`, `main.py`)
- Base `Check` class with `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, and `FileAgeCheck`.
- External threshold and folder settings in `config.json` with validation in `config.py`.
- Colour-coded terminal output (`OK`, `WARN`, `FAIL`), rolling 50-run `history.json`, and `python main.py --summary`.

### Week 3: Website Uptime Monitoring (`website_check.py`, `uptime.csv`)
- `WebsiteCheck` sends HTTP GET requests with `requests` (5-second timeout) and measures response time in milliseconds.
- Evaluates `OK` (`2xx` <= 2000 ms), `WARN` (`2xx` > 2000 ms), and `FAIL` (`4xx`/`5xx`, timeout, connection error, or missing `expected_word`).
- Appends website results to `uptime.csv` and generates `python main.py --uptime-report`.

### Week 4: Scheduled Monitoring, Smart Alerts, HTML Dashboard & Pytest (`alerts.py`, `dashboard.py`, `tests/`)
- **Watch Mode**: `python main.py watch --every 60` runs checks repeatedly on a configurable interval and stops gracefully on `Ctrl+C`.
- **Smart Alert System**: Tracks consecutive failures per check, emits `[ALERT]` only after 2 consecutive failures, writes to `alerts.log`, avoids duplicate alerts during ongoing outages, and emits `[RECOVERED]` when a check returns to `OK`.
- **HTML Status Dashboard**: Automatically generates `status.html` after every monitoring round with summary cards, status badges, response times, mobile-responsive layout, and `<meta http-equiv="refresh">`.
- **Automated Testing**: `pytest` suite in `tests/test_monitor.py` using temporary files and mocked HTTP requests.

## 3. Technologies Used

- **Python 3** (`argparse`, `csv`, `datetime`, `html`, `json`, `os`, `shutil`, `time`)
- **Requests** (`requests` HTTP client)
- **Pytest** (`pytest` automated testing framework)
- **HTML5 & CSS3** (responsive `status.html` dashboard with meta auto-refresh)

## 4. Project Folder Structure

```text
System-Health-Monitor/
│
├── main.py             # CLI entry point (normal, watch, --summary, --uptime-report)
├── checks.py           # Check base class, system checks, and check factory
├── website_check.py    # WebsiteCheck class, CSV logger, and uptime report stats
├── alerts.py           # AlertManager for consecutive failures, recovery, and alerts.log
├── dashboard.py        # Responsive HTML dashboard generator (status.html)
├── config.py           # Configuration loader and validator
├── config.json         # System thresholds and monitored websites
├── requirements.txt    # Python dependencies (requests, pytest)
├── tests/
│   └── test_monitor.py # Automated pytest suite (mocked requests & temp files)
├── status.html         # Generated HTML status dashboard
├── alerts.log          # Generated alert and recovery log
├── history.json        # Rolling history of up to 50 monitoring runs
├── uptime.csv          # Append-only CSV log of website checks
├── monitor.py          # Week 1 interactive folder scanner
├── health_log.txt      # Week 1 append-only scan log
├── screenshots/        # Terminal and dashboard screenshots
└── README.md           # Project documentation
```

## 5. Installation Instructions

1. Clone or open the `System-Health-Monitor` folder.
2. Activate your virtual environment (if using `.venv`) and install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

## 6. How to Run Normal Monitoring

Run all system and website checks once, update `history.json`, `uptime.csv`, and `status.html`:

```bash
python main.py
```

Additional reporting commands:

```bash
python main.py --uptime-report
python main.py --summary
```

## 7. How to Run Scheduled Monitoring (Watch Mode)

Run monitoring repeatedly every 60 seconds (default):

```bash
python main.py watch --every 60
```

Press `Ctrl+C` at any time to stop monitoring cleanly.

## 8. How to View the HTML Dashboard

After running `python main.py` or `python main.py watch`, open `status.html` in any web browser. The dashboard displays total checks, `OK`/`WARN`/`FAIL` summary cards, check details, and refreshes automatically.

## 9. How to Run Automated Tests

Run the `pytest` suite (uses mocked responses and temporary files without touching real logs):

```bash
python -m pytest -v
```

## 10. Example Terminal Output

```text
========================================
       SYSTEM MONITORING TOOL
========================================

[OK] Disk Space: 88.6% free (17.7 GB of 20.0 GB)
[OK] Folder Size: 16.9 MB / 1000 MB limit (1 folder(s))
[OK] Large Files: 0 files found (>500 MB)
[OK] File Age: Latest file updated 0.2 day(s) ago (limit: 7 day(s))
[OK] Website (https://www.google.com): HTTP 200 | 707.9 ms
[OK] Website (https://github.com): HTTP 200 | 563.1 ms
[OK] Website (https://en.wikipedia.org): HTTP 200 | 630.8 ms
[OK] Website (https://www.python.org): HTTP 200 | 222.9 ms
[OK] Website (https://example.com): HTTP 200 | 607.5 ms
[FAIL] Website (https://this-domain-does-not-exist-12345.invalid): HTTP N/A | N/A | Connection error (unreachable or DNS lookup failed)

========================================
Monitoring completed successfully!
========================================
```

## 11. Screenshots

Project screenshots are stored in the `screenshots/` directory:

- `screenshots/output.png` — Week 1 terminal output
- `screenshots/output1task2.png` — Week 2 monitoring output
- `screenshots/output2task2.png` — Week 2 summary output
