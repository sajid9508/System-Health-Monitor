# PySentinel – System Health & Website Uptime Monitor

## 1. Project Introduction

**PySentinel** (`System-Health-Monitor`) is a modular Python command-line monitoring suite built progressively across Weeks 1–3 of the SkillMe Remote Internship. It combines local system health diagnostics (disk space, folder size, large files, and file freshness) with automated website uptime and response-time monitoring.

## 2. Project Objectives

- Monitor local disk capacity, directory sizes, large files, and backup freshness from a single tool.
- Use **Object-Oriented Programming (OOP)** and external JSON configuration so checks and thresholds can be updated without changing Python code.
- Monitor website availability, HTTP status codes, and response latency using Python `requests`.
- Persist historical runs in JSON (`history.json`) and website uptime metrics in CSV (`uptime.csv`) for reporting.
- Handle missing folders, invalid configurations, timeouts, and network outages gracefully without crashing.

## 3. Features

### Week 1: System Monitoring (`monitor.py`)
- **Disk Space Monitoring**: Reports total, used, and free space in GB using `shutil.disk_usage()`.
- **Folder Size Monitoring**: Recursively calculates total folder size with `os.walk()`, skipping inaccessible files safely.
- **Large File Detection**: Lists the top 5 largest files sorted in descending order with readable units (`B`, `KB`, `MB`, `GB`, `TB`).
- **File Extension Summary**: Counts files by extension.
- **Health Logging**: Appends a timestamped summary line to `health_log.txt` after every successful scan.

### Week 2: Configurable Checks with Classes (`checks.py`, `config.py`, `main.py`)
- **OOP Architecture**: Base `Check` class with `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, and `FileAgeCheck`.
- **Extensible Registry**: Uses `@register_check` and `create_checks()` so new checks run automatically without editing the main loop.
- **JSON Configuration**: Thresholds and watched paths are loaded and validated from `config.json`.
- **Status Classification**: Every check returns `OK`, `WARN`, or `FAIL` with ANSI colour-coded terminal output (`Green`, `Yellow`, `Red`).
- **History Logging & Summary**: Saves up to 50 runs in `history.json` and displays per-check failure totals via `python main.py --summary`.

### Week 3: Website Uptime Monitoring (`website_check.py`, `uptime.csv`)
- **HTTP GET Monitoring**: Checks configured websites in `config.json` with a 5-second timeout using `requests`.
- **Status & Latency Evaluation**:
  - `OK`: HTTP `2xx` response within `2000 ms`.
  - `WARN`: HTTP `2xx` response slower than `2000 ms`.
  - `FAIL`: HTTP `4xx`/`5xx`, timeout, connection error, or request failure.
- **Optional Content Check**: Verifies an optional `expected_word` appears in the response body (e.g., `"Google"`, `"GitHub"`).
- **CSV Logging**: Appends every website check to `uptime.csv` with automatic column header creation.
- **Uptime & Latency Report**: Generates a formatted terminal table with total checks, successful/failed counts, uptime percentage, and average response time via `python main.py --uptime-report`.

## 4. Technologies Used

- **Python** (3.8+)
- **Requests** (`requests` HTTP library)
- **JSON** (`config.json` configuration and `history.json` run history)
- **CSV** (Python built-in `csv` module for `uptime.csv`)
- **Object-Oriented Programming (OOP)** (`Check` base class and specialized check subclasses)

## 5. Project Folder Structure

```text
System-Health-Monitor/
│
├── main.py             # CLI entry point, colour output, history, --summary & --uptime-report
├── checks.py           # Check base class, system check subclasses, and factory
├── website_check.py    # WebsiteCheck class, CSV logger, and uptime statistics
├── config.py           # Configuration loader and threshold validator
├── config.json         # System thresholds and monitored websites
├── requirements.txt    # Python dependencies (requests)
├── history.json        # Rolling history of up to 50 monitoring runs
├── uptime.csv          # Append-only CSV log of website checks
├── monitor.py          # Week 1 interactive folder scanner (shared helpers)
├── health_log.txt      # Week 1 append-only scan log
├── screenshots/        # Terminal output screenshots
├── .gitignore          # Excludes __pycache__, *.pyc, virtualenvs, and temp files
└── README.md           # Project documentation
```

## 6. Installation Instructions

1. Clone the repository and open the project folder:
   ```bash
   git clone https://github.com/sajid9508/System-Health-Monitor.git
   cd System-Health-Monitor
   ```
2. Verify Python 3 is installed:
   ```bash
   python --version
   ```

## 7. How to Install Requirements

Install the required `requests` package from `requirements.txt`:

```bash
pip install -r requirements.txt
```

## 8. How to Run the Monitoring Program

Run all system and website checks together:

```bash
python main.py
```

Additional commands:

```bash
# View historical failure counts across runs stored in history.json
python main.py --summary

# Run the Week 1 interactive folder scanner
python monitor.py
```

## 9. How to Generate the Uptime Report

Read `uptime.csv` and display per-website uptime and average response times:

```bash
python main.py --uptime-report
```

## 10. Example Terminal Output

### Combined Monitoring Run (`python main.py`)

```text
========================================
       SYSTEM MONITORING TOOL
========================================

[OK] Disk Space: 88.7% free (17.8 GB of 20.0 GB)
[OK] Folder Size: 1.1 MB / 1000 MB limit (1 folder(s))
[OK] Large Files: 0 files found (>500 MB)
[WARN] File Age: No files updated within 7 day(s) (latest: 7.3 days ago)
[OK] Website (https://www.google.com): HTTP 200 | 1067.5 ms
[WARN] Website (https://github.com): HTTP 200 | 9470.6 ms | Slow response (>2000 ms)
[WARN] Website (https://en.wikipedia.org): HTTP 200 | 11901.8 ms | Slow response (>2000 ms)
[OK] Website (https://www.python.org): HTTP 200 | 692.6 ms
[WARN] Website (https://example.com): HTTP 200 | 5749.0 ms | Slow response (>2000 ms)
[FAIL] Website (https://this-domain-does-not-exist-12345.invalid): HTTP N/A | N/A | Connection error (unreachable or DNS lookup failed)

========================================
Monitoring completed successfully!
========================================
```

### Website Uptime Report (`python main.py --uptime-report`)

```text
==================================================================================
                          WEBSITE UPTIME REPORT
==================================================================================

URL                                        Checks Success Failed  Uptime %  Avg Latency
---------------------------------------------------------------------------------------
https://www.google.com                          4       4      0    100.0%    4361.8 ms
https://github.com                              4       4      0    100.0%    4004.6 ms
https://en.wikipedia.org                        4       4      0    100.0%    4820.7 ms
https://www.python.org                          4       4      0    100.0%    3074.2 ms
https://example.com                             4       4      0    100.0%    4215.7 ms
https://this-domain-does-not-exist-123...       4       0      4      0.0%          N/A

==================================================================================
```

## 11. CSV Report Explanation

Every website check performed by `python main.py` appends one row to `uptime.csv` with the following columns:

| Column | Description |
| :--- | :--- |
| `Timestamp` | Date and time of the monitoring run (`YYYY-MM-DD HH:MM:SS`) |
| `URL` | Target website URL |
| `HTTP Status Code` | HTTP response code (or `N/A` if the request failed to connect) |
| `Response Time (ms)` | Round-trip request time in milliseconds (or `N/A` on connection/timeout failure) |
| `Status` | `OK`, `WARN`, or `FAIL` |
| `Details` | `OK` or a readable explanation of the warning/failure |

When `python main.py --uptime-report` runs, it groups rows by `URL` and calculates:
- `Uptime Percentage = (Successful Checks / Total Checks) * 100` (where `OK` and `WARN` count as successful responses).
- `Avg Latency` across all numeric response times for that URL.

## 12. Error Handling Explanation

- **Configuration Errors (`config.py`)**: Missing `config.json`, invalid JSON syntax, or invalid threshold values raise `ConfigError` and display a clear `[FAIL] Configuration Error` message without a traceback.
- **Filesystem Errors (`checks.py`, `monitor.py`)**: Missing folders, permission errors, and unreadable nested files are caught (`FileNotFoundError`, `NotADirectoryError`, `PermissionError`, `OSError`) so one failing check returns `FAIL` without stopping other checks.
- **Network Errors (`website_check.py`)**: `requests.exceptions.Timeout`, `requests.exceptions.ConnectionError`, and `requests.exceptions.RequestException` are caught separately. If one site is unreachable or offline, it is recorded as `FAIL` and the program continues checking all remaining sites.
- **Corrupted History or Missing CSV (`main.py`, `website_check.py`)**: Corrupted `history.json` recovers cleanly with a warning, and missing or empty `uptime.csv` files are handled safely by `--uptime-report`.

## 13. Testing Instructions

- **Normal & Report Runs**:
  ```bash
  python main.py
  python main.py --uptime-report
  python main.py --summary
  ```
- **Manual Offline Test**:
  1. Disconnect Wi-Fi / Ethernet on your machine.
  2. Run `python main.py`.
  3. Confirm each website check reports `[FAIL]` with a connection error instead of crashing, and `uptime.csv` records the failed checks.
  4. Reconnect your internet afterward.

## 14. Future Improvements

- Add retry logic with configurable retry count for transient network timeouts.
- Support parallel website checks using `concurrent.futures.ThreadPoolExecutor` for faster execution on large site lists.
- Add email or Slack webhook notifications when a `FAIL` status occurs.
- Export combined system and website reports to HTML or JSON.
