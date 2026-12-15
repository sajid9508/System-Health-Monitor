# System-Health-Monitor (PySentinel)

**PySentinel** is a beginner-friendly, modular Python monitoring suite that combines local system health diagnostics with automated website uptime monitoring.

## Features by Week

### Week 1: Interactive System Health Utility (`monitor.py`)
- Monitors disk usage (`shutil.disk_usage()`), recursive folder size (`os.walk()`), top 5 largest files, and file extension counts.
- Formats byte sizes into human-readable units (`B`, `KB`, `MB`, `GB`, `TB`).
- Logs each scan in append-only mode to `health_log.txt`.

### Week 2: Configurable OOP Monitoring (`checks.py`, `config.py`, `main.py`)
- Object-oriented `Check` base class with `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, and `FileAgeCheck`.
- Extensible `@register_check` / `create_checks()` registry-factory architecture.
- External threshold and folder settings in `config.json` with validation in `config.py`.
- Colour-coded terminal output (`OK` = Green, `WARN` = Yellow, `FAIL` = Red).
- Rolling 50-run history in `history.json` and historical failure summary via `--summary`.

### Week 3: Website Uptime Monitoring with Requests (`website_check.py`, `uptime.csv`)
- `WebsiteCheck` class using `requests.get()` with a 5-second timeout and millisecond latency measurement.
- Evaluates HTTP status codes and response times (`2xx` <= 2000 ms -> `OK`, `2xx` > 2000 ms -> `WARN`, `4xx`/`5xx`/timeout/connection error -> `FAIL`).
- Optional expected-word content verification (e.g., checking `"Google"` on Google, `"GitHub"` on GitHub).
- Separate exception handling for `Timeout`, `ConnectionError`, and `RequestException` so one unreachable site never crashes the tool.
- Appends every website check to `uptime.csv` with automatic header creation.
- Generates a formatted uptime percentage and average latency table via `--uptime-report`.

## Technologies Used

- **Language**: Python 3 (3.8+)
- **External Library**: `requests` (HTTP client)
- **Python Standard Library**: `argparse`, `collections`, `csv`, `datetime`, `json`, `os`, `shutil`, `sys`, `time`

## Project Structure

```text
System-Health-Monitor/
│
├── main.py             # CLI entry point, colour output, history, --summary & --uptime-report
├── checks.py           # Check base class, system checks, and check factory
├── website_check.py    # WebsiteCheck class, CSV logger, and uptime report stats
├── config.py           # Configuration loader and validator
├── config.json         # System thresholds and monitored websites list
├── requirements.txt    # Python dependencies (requests)
├── history.json        # Rolling history of up to 50 monitoring runs
├── uptime.csv          # Append-only CSV log of website checks
├── monitor.py          # Week 1 interactive utility (also provides shared helpers)
├── health_log.txt      # Week 1 append-only scan log
├── screenshots/        # Terminal screenshots
└── README.md           # Project documentation
```

## Installation Instructions

1. Ensure Python 3 is installed (`python --version`).
2. Install dependencies from `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run the Project

Run all system and website checks together:

```bash
python main.py
```

View the Week 2 historical failure summary (`history.json`):

```bash
python main.py --summary
```

Run the Week 1 interactive folder scanner:

```bash
python monitor.py
```

## How to Run the Website Uptime Report

Read `uptime.csv` and display total checks, successful/failed counts, uptime percentage, and average response time per website:

```bash
python main.py --uptime-report
```

## Example Terminal Output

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
https://www.google.com                          1       1      0    100.0%    1067.5 ms
https://github.com                              1       1      0    100.0%    9470.6 ms
https://en.wikipedia.org                        1       1      0    100.0%   11901.8 ms
https://www.python.org                          1       1      0    100.0%     692.6 ms
https://example.com                             1       1      0    100.0%    5749.0 ms
https://this-domain-does-not-exist-123...       1       0      1      0.0%          N/A

==================================================================================
```
