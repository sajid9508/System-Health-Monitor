# System Health Monitor

A beginner-friendly, terminal-based Python utility built for the **SkillMe Remote Internship – Week 1** task. It inspects disk space, calculates recursive folder size, identifies the top 5 largest files, summarizes file types by extension, and logs every successful scan to `health_log.txt`.

## Objectives

- Practice building a structured Python CLI utility using only the **Python Standard Library**.
- Work with filesystem traversal, disk metrics, human-readable unit formatting, and timestamps.
- Implement defensive error handling so missing paths or inaccessible files never crash the tool.
- Maintain a persistent, append-only scan history log.

## Features

- **Disk Usage Monitoring**: Reports total, used, and free space (in GB) for the target drive using `shutil.disk_usage()`.
- **Recursive Folder Size**: Traverses subdirectories with `os.walk()` to compute total accessible folder size.
- **Top 5 Largest Files**: Finds and sorts the 5 largest files in descending order with human-readable sizes (`B`, `KB`, `MB`, `GB`, `TB`).
- **File Extension Summary** *(Optional Feature)*: Counts files by extension (for example, `PY: 1, TXT: 1, MD: 1`).
- **Default Current Directory**: Pressing `Enter` on an empty prompt automatically scans the current working directory.
- **Resilient Error Handling**: Gracefully handles `FileNotFoundError`, `PermissionError`, `NotADirectoryError`, and `OSError`.
- **Automatic Append-Only Logging**: Appends one timestamped summary line per successful run to `health_log.txt` without overwriting prior entries.

## Technology Stack

- **Language**: Python 3
- **Libraries**: Python Standard Library only (`os`, `shutil`, `datetime`, `collections`)
- **Interface**: Cross-platform Desktop Terminal / Command Prompt / PowerShell

## Project Structure

```text
System-Health-Monitor/
│
├── monitor.py
├── health_log.txt
├── README.md
└── screenshots/
```

## Installation Instructions

1. Ensure **Python 3.8+** is installed on your machine (`python --version`).
2. Clone or download the `System-Health-Monitor` folder.
3. No external packages or `pip install` steps are required because the project uses only the Python Standard Library.

## Execution Commands

Navigate to the project directory and run:

```bash
cd System-Health-Monitor
python monitor.py
```

When prompted:
- Enter any valid folder path (for example, `C:\Users\YourName\Downloads` or `./screenshots`), **or**
- Press `Enter` with blank input to scan the current working directory.

## Sample Output

```text
================================================
             SYSTEM HEALTH MONITOR
================================================

Enter folder path (leave blank for current folder): 

[1] DISK INFORMATION
-----------------------------------------------
Total Space : 20.02 GB
Used Space  : 2.23 GB
Free Space  : 17.79 GB

[2] FOLDER INFORMATION
-----------------------------------------------
Folder Name : System-Health-Monitor
Folder Path : E:\System-Health-Monitor
Folder Size : 18.8 KB
Scan Time   : 2026-12-03 04:36:34

[3] TOP 5 LARGEST FILES
-----------------------------------------------
1. monitor.py - 7.1 KB
2. health_log.txt - 73 B

[4] FILE EXTENSION SUMMARY
-----------------------------------------------
TXT: 1, PY: 1

[5] SYSTEM STATUS
-----------------------------------------------
Scan Completed Successfully!

[6] REPORT STATUS
-----------------------------------------------
health_log.txt updated successfully.

================================================
                  THANK YOU!
================================================
```

Sample `health_log.txt` entry:

```text
[2026-12-03 04:36:34] Free Disk Space: 17.79 GB | Folder Size: 18.8 KB
```

## Screenshots

Store terminal execution screenshots inside the `screenshots/` folder (for example, `screenshots/terminal_run.png`) and reference them here:

```markdown
![System Health Monitor Output](screenshots/terminal_run.png)
```

## Future Improvements

- Add CPU and memory monitoring as an optional module.
- Export scan reports to CSV or JSON alongside `health_log.txt`.
- Support command-line flags (for example, `--path` and `--top`) via `argparse` for non-interactive automation.
- Add threshold alerts when free disk space drops below a configurable percentage.

