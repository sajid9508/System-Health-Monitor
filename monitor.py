"""System Health Monitor - SkillMe Remote Internship (Week 1).

A beginner-friendly desktop terminal utility built with the Python Standard
Library to inspect disk space, calculate recursive folder size, list the
largest files, summarize file extensions, and append scan reports to a log.
"""

from collections import Counter
from datetime import datetime
import os
import shutil

BYTES_PER_KB = 1024
BYTES_PER_GB = 1024 ** 3
LOG_FILENAME = "health_log.txt"


def disk_usage(path):
    """Return total, used, and free disk space in GB for the given path."""
    usage = shutil.disk_usage(path)
    total_gb = round(usage.total / BYTES_PER_GB, 2)
    used_gb = round(usage.used / BYTES_PER_GB, 2)
    free_gb = round(usage.free / BYTES_PER_GB, 2)
    return total_gb, used_gb, free_gb


def folder_size(path):
    """Return the total size in bytes of all accessible files under path."""
    total_bytes = 0

    for root, _, files in os.walk(path, onerror=lambda _err: None):
        for filename in files:
            filepath = os.path.join(root, filename)
            # Skip symbolic links so broken or circular links do not distort sizes.
            if os.path.islink(filepath):
                continue
            try:
                total_bytes += os.path.getsize(filepath)
            except (FileNotFoundError, PermissionError, OSError):
                continue

    return total_bytes


def largest_files(path, n=5):
    """Return up to n (size, filepath) tuples sorted from largest to smallest."""
    if n <= 0:
        return []

    file_sizes = []

    for root, _, files in os.walk(path, onerror=lambda _err: None):
        for filename in files:
            filepath = os.path.join(root, filename)
            if os.path.islink(filepath):
                continue
            try:
                size = os.path.getsize(filepath)
                file_sizes.append((size, filepath))
            except (FileNotFoundError, PermissionError, OSError):
                continue

    file_sizes.sort(key=lambda item: item[0], reverse=True)
    return file_sizes[:n]


def human_size(num_bytes):
    """Convert a byte count into a human-readable string (B, KB, MB, GB, TB)."""
    if num_bytes < 0:
        num_bytes = 0

    if num_bytes < BYTES_PER_KB:
        return f"{int(num_bytes)} B"

    units = ["KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for unit in units:
        size /= BYTES_PER_KB
        if size < BYTES_PER_KB or unit == units[-1]:
            return f"{size:.1f} {unit}"

    return f"{size:.1f} TB"


def extension_summary(path, top_n=8):
    """Return top file extension counts under path as (extension, count) tuples."""
    counts = Counter()

    for root, _, files in os.walk(path, onerror=lambda _err: None):
        for filename in files:
            filepath = os.path.join(root, filename)
            if os.path.islink(filepath):
                continue
            _, ext = os.path.splitext(filename)
            label = ext[1:].upper() if ext else "NO EXT"
            counts[label] += 1

    return counts.most_common(top_n)


def resolve_target_folder(raw_input):
    """Normalize user input and validate that the target directory exists."""
    cleaned = raw_input.strip().strip('"').strip("'")
    target_path = os.getcwd() if not cleaned else os.path.abspath(os.path.expanduser(cleaned))

    if not os.path.exists(target_path):
        raise FileNotFoundError(f"The folder '{target_path}' does not exist.")
    if not os.path.isdir(target_path):
        raise NotADirectoryError(f"'{target_path}' is not a valid folder.")

    # Verify the root folder itself can be opened before scanning.
    os.listdir(target_path)
    return target_path


def append_log_entry(log_path, timestamp, free_gb, folder_bytes):
    """Append exactly one formatted summary line for a successful scan."""
    entry = (
        f"[{timestamp}] "
        f"Free Disk Space: {free_gb:.2f} GB | "
        f"Folder Size: {human_size(folder_bytes)}\n"
    )
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write(entry)


def print_header():
    """Display the application banner."""
    print("=" * 48)
    print("             SYSTEM HEALTH MONITOR")
    print("=" * 48)
    print()


def print_footer():
    """Display the closing banner."""
    print()
    print("=" * 48)
    print("                  THANK YOU!")
    print("=" * 48)


def print_section(number, title):
    """Print a consistent numbered section heading."""
    print(f"\n[{number}] {title}")
    print("-" * 47)


def main():
    """Run the interactive System Health Monitor terminal workflow."""
    print_header()

    try:
        user_input = input("Enter folder path (leave blank for current folder): ")
    except (EOFError, KeyboardInterrupt):
        print("\nScan cancelled by user.")
        print_footer()
        return

    try:
        target_path = resolve_target_folder(user_input)
        total_gb, used_gb, free_gb = disk_usage(target_path)
        total_folder_bytes = folder_size(target_path)
        top_files = largest_files(target_path, 5)
        ext_counts = extension_summary(target_path)
        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    except FileNotFoundError as exc:
        print(f"\nError: {exc}")
        print("Please check the folder path and try again.")
        print_footer()
        return
    except PermissionError:
        print("\nError: Permission denied when accessing the selected folder.")
        print("Please choose a folder you have permission to read.")
        print_footer()
        return
    except OSError as exc:
        print(f"\nError: Unable to inspect the selected folder ({exc}).")
        print_footer()
        return

    folder_name = os.path.basename(target_path) or target_path

    print_section(1, "DISK INFORMATION")
    print(f"Total Space : {total_gb:.2f} GB")
    print(f"Used Space  : {used_gb:.2f} GB")
    print(f"Free Space  : {free_gb:.2f} GB")

    print_section(2, "FOLDER INFORMATION")
    print(f"Folder Name : {folder_name}")
    print(f"Folder Path : {target_path}")
    print(f"Folder Size : {human_size(total_folder_bytes)}")
    print(f"Scan Time   : {scan_time}")

    print_section(3, "TOP 5 LARGEST FILES")
    if top_files:
        for index, (size, filepath) in enumerate(top_files, start=1):
            rel_path = os.path.relpath(filepath, target_path)
            print(f"{index}. {rel_path} - {human_size(size)}")
    else:
        print("No accessible files found in this folder.")

    print_section(4, "FILE EXTENSION SUMMARY")
    if ext_counts:
        summary_text = ", ".join(f"{ext}: {count}" for ext, count in ext_counts)
        print(summary_text)
    else:
        print("No files available to summarize.")

    print_section(5, "SYSTEM STATUS")
    print("Scan Completed Successfully!")

    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), LOG_FILENAME)
    print_section(6, "REPORT STATUS")
    try:
        append_log_entry(log_path, scan_time, free_gb, total_folder_bytes)
        print(f"{LOG_FILENAME} updated successfully.")
    except OSError as exc:
        print(f"Warning: Could not write to {LOG_FILENAME} ({exc}).")

    print_footer()


if __name__ == "__main__":
    main()

