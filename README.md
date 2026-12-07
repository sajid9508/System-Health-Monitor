# Configurable System Monitoring Tool

A beginner-friendly, object-oriented Python system monitoring utility built on top of the Week 1 **System Health Monitor** project. It checks disk space, folder size, large files, and backup file freshness using thresholds defined in `config.json`, displays colour-coded terminal output (`OK`, `WARN`, `FAIL`), saves up to 50 historical runs in `history.json`, and provides a failure summary via `--summary`.

## Project Overview

This project upgrades the original procedural Week 1 terminal utility (`monitor.py`) into a modular Object-Oriented Programming (OOP) monitoring suite:

- Each health check is implemented as a subclass of a base `Check` class inside `checks.py`.
- All thresholds and watched folders are stored externally in `config.json` and validated by `config.py`.
- `main.py` executes all registered checks automatically using a check registry/factory pattern, prints ANSI colour-coded results, and maintains a rolling 50-run history in `history.json`.
- Existing Week 1 helper functions (`folder_size()` and `human_size()` in `monitor.py`) are reused directly by `checks.py`, and `monitor.py` remains available for standalone interactive scans.

## Features

- **OOP Check Architecture**: Base `Check` class with `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, and stretch-goal `FileAgeCheck`.
- **Extensible Registry Pattern**: New checks registered with `@register_check` run automatically without modifying the main execution loop.
- **External JSON Configuration**: Adjust thresholds and folders in `config.json` without touching Python code.
- **Colour-Coded Terminal Output**: Green for `OK`, Yellow for `WARN`, and Red for `FAIL` (with Windows ANSI support via `os.system("")`).
- **Rolling History Storage**: Saves every run in `history.json` with `run_id`, `timestamp`, and check results, automatically keeping only the latest 50 runs.
- **Historical Failure Summary**: View failure counts per check across saved runs with `python main.py --summary`.
- **Defensive Error Handling**: Handles missing folders, permission errors, invalid `config.json` values, and corrupted `history.json` files gracefully without crashing.

## Technologies Used

- **Language**: Python 3 (3.8+ recommended)
- **Libraries**: Python Standard Library only (`argparse`, `datetime`, `json`, `os`, `shutil`, `sys`, `time`, `collections`) — no external packages required.

## Project Folder Structure

```text
System-Health-Monitor/
│
├── main.py             # CLI entry point, colour output, history & --summary
├── checks.py           # Check base class, subclasses, and registry/factory
├── config.py           # Configuration loader and threshold validator
├── config.json         # Configurable thresholds and watched folders
├── history.json        # Rolling history of up to 50 monitoring runs
├── monitor.py          # Preserved Week 1 interactive utility (reused helpers)
├── health_log.txt      # Week 1 append-only scan log
├── screenshots/        # Terminal screenshots
└── README.md           # Project documentation
```

## Installation Instructions

1. Verify Python 3 is installed:
   ```bash
   python --version
   ```
2. Open a terminal inside the `System-Health-Monitor` folder.
3. No `pip install` or `requirements.txt` installation is needed because the project uses only the Python Standard Library.

## Configuration Instructions

Edit `config.json` to customize monitoring thresholds and folders:

```json
{
    "min_free_percent": 20,
    "disk_fail_percent": 5,
    "max_folder_mb": 1000,
    "folder_warn_percent": 80,
    "large_file_mb": 500,
    "max_large_files": 3,
    "watch_folders": [
        "."
    ],
    "disk_path": ".",
    "backup_folder": "screenshots",
    "max_file_age_days": 7
}
```

| Setting | Purpose |
| :--- | :--- |
| `min_free_percent` | Free disk percentage below which `Disk Space` returns `WARN` |
| `disk_fail_percent` | Free disk percentage at or below which `Disk Space` returns `FAIL` |
| `max_folder_mb` | Combined folder size limit in MB before `Folder Size` returns `FAIL` |
| `folder_warn_percent` | Percentage of `max_folder_mb` that triggers `WARN` |
| `large_file_mb` | File size threshold in MB for `Large Files` |
| `max_large_files` | Number of large files that triggers `FAIL` (`> 0` and `< max_large_files` triggers `WARN`) |
| `watch_folders` | List of folder paths monitored by `Folder Size` and `Large Files` |
| `disk_path` | Path whose drive is checked by `Disk Space` (defaults to `.`) |
| `backup_folder` | Folder checked by `File Age` |
| `max_file_age_days` | Maximum days since latest file modification before `File Age` returns `WARN` |

## How to Run the Application

Run all configured checks and record the results to `history.json`:

```bash
python main.py
```

*(Optional)* Run the original Week 1 interactive folder scanner:

```bash
python monitor.py
```

## How to View Monitoring Summary

View total `FAIL` counts per check across all saved runs in `history.json`:

```bash
python main.py --summary
```

## Example Terminal Output

### Normal Run (`python main.py`)

```text
========================================
       SYSTEM MONITORING TOOL
========================================

[OK] Disk Space: 88.7% free (17.8 GB of 20.0 GB)
[OK] Folder Size: 29.6 MB / 1000 MB limit (1 folder(s))
[OK] Large Files: 0 files found (>500 MB)
[OK] File Age: Latest file updated 4.6 day(s) ago (limit: 7 day(s))

========================================
Monitoring completed successfully!
========================================
```

### Summary View (`python main.py --summary`)

```text
========================================
         MONITORING SUMMARY
========================================

Disk Space: 0 failures
Folder Size: 0 failures
Large Files: 0 failures
File Age: 0 failures

Total Monitoring Runs: 1

========================================
```

## Example `history.json` Data

```json
[
    {
        "run_id": 1,
        "timestamp": "2026-12-08 03:36:16",
        "results": [
            {
                "name": "Disk Space",
                "status": "OK",
                "detail": "88.7% free (17.8 GB of 20.0 GB)"
            },
            {
                "name": "Folder Size",
                "status": "OK",
                "detail": "29.6 MB / 1000 MB limit (1 folder(s))"
            },
            {
                "name": "Large Files",
                "status": "OK",
                "detail": "0 files found (>500 MB)"
            },
            {
                "name": "File Age",
                "status": "OK",
                "detail": "Latest file updated 4.6 day(s) ago (limit: 7 day(s))"
            }
        ]
    }
]
```
