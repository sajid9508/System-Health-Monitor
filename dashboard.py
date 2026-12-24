"""HTML status dashboard generator for PySentinel."""

import html


def generate_html_dashboard(results, timestamp, output_path, refresh_seconds=60):
    """Generate a responsive status.html dashboard from the latest check results."""
    total_checks = len(results)
    ok_count = sum(1 for item in results if item.get("status") == "OK")
    warn_count = sum(1 for item in results if item.get("status") == "WARN")
    fail_count = sum(1 for item in results if item.get("status") == "FAIL")

    rows_html = []
    for item in results:
        name = html.escape(str(item.get("name", "Unknown Check")))
        status = str(item.get("status", "FAIL")).upper()
        if status not in ("OK", "WARN", "FAIL"):
            status = "FAIL"
        detail = html.escape(str(item.get("detail", "")))

        raw_ms = item.get("response_time_ms")
        if isinstance(raw_ms, (int, float)):
            response_text = f"{raw_ms:.1f} ms"
        else:
            response_text = "&mdash;"

        badge_class = f"badge-{status.lower()}"
        rows_html.append(
            f"""
            <tr>
                <td data-label="Check Name">{name}</td>
                <td data-label="Status"><span class="badge {badge_class}">{status}</span></td>
                <td data-label="Response Time">{response_text}</td>
                <td data-label="Details">{detail}</td>
            </tr>"""
        )

    table_rows = "\n".join(rows_html) if rows_html else """
            <tr>
                <td colspan="4" class="empty-row">No monitoring checks recorded yet.</td>
            </tr>"""

    safe_timestamp = html.escape(str(timestamp))

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="refresh" content="{int(refresh_seconds)}">
    <title>PySentinel System Monitor</title>
    <style>
        :root {{
            --bg: #0f172a;
            --surface: #1e293b;
            --border: #334155;
            --text: #f8fafc;
            --muted: #94a3b8;
            --ok: #22c55e;
            --ok-bg: rgba(34, 197, 94, 0.16);
            --warn: #f59e0b;
            --warn-bg: rgba(245, 158, 11, 0.16);
            --fail: #ef4444;
            --fail-bg: rgba(239, 68, 68, 0.16);
        }}
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.5;
            padding: 24px 16px;
        }}
        .container {{
            max-width: 1020px;
            margin: 0 auto;
        }}
        header {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 24px;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--border);
        }}
        h1 {{
            font-size: 1.65rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }}
        .meta {{
            color: var(--muted);
            font-size: 0.9rem;
        }}
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
            gap: 14px;
            margin-bottom: 24px;
        }}
        .card {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 16px;
        }}
        .card-label {{
            font-size: 0.85rem;
            color: var(--muted);
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .card-value {{
            font-size: 1.8rem;
            font-weight: 700;
            margin-top: 6px;
        }}
        .value-ok {{ color: var(--ok); }}
        .value-warn {{ color: var(--warn); }}
        .value-fail {{ color: var(--fail); }}
        .table-wrap {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 10px;
            overflow: hidden;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            text-align: left;
            padding: 13px 16px;
            border-bottom: 1px solid var(--border);
            font-size: 0.95rem;
        }}
        th {{
            background: rgba(15, 23, 42, 0.5);
            color: var(--muted);
            font-weight: 600;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        .badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }}
        .badge-ok {{ color: var(--ok); background: var(--ok-bg); }}
        .badge-warn {{ color: var(--warn); background: var(--warn-bg); }}
        .badge-fail {{ color: var(--fail); background: var(--fail-bg); }}
        .empty-row {{
            text-align: center;
            color: var(--muted);
            padding: 24px;
        }}
        @media (max-width: 640px) {{
            table, thead, tbody, th, td, tr {{
                display: block;
            }}
            thead {{
                display: none;
            }}
            tr {{
                border-bottom: 1px solid var(--border);
                padding: 10px 0;
            }}
            td {{
                border: none;
                padding: 6px 14px;
                display: flex;
                justify-content: space-between;
                gap: 12px;
                word-break: break-word;
            }}
            td::before {{
                content: attr(data-label);
                font-weight: 600;
                color: var(--muted);
                flex-shrink: 0;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>PySentinel System Monitor</h1>
                <p class="meta">Last updated: {safe_timestamp} &middot; Auto-refresh every {int(refresh_seconds)}s</p>
            </div>
        </header>

        <section class="summary-grid">
            <div class="card">
                <div class="card-label">Total Checks</div>
                <div class="card-value">{total_checks}</div>
            </div>
            <div class="card">
                <div class="card-label">OK</div>
                <div class="card-value value-ok">{ok_count}</div>
            </div>
            <div class="card">
                <div class="card-label">Warnings</div>
                <div class="card-value value-warn">{warn_count}</div>
            </div>
            <div class="card">
                <div class="card-label">Failures</div>
                <div class="card-value value-fail">{fail_count}</div>
            </div>
        </section>

        <section class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Check Name</th>
                        <th>Status</th>
                        <th>Response Time</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody>{table_rows}
                </tbody>
            </table>
        </section>
    </div>
</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as html_file:
        html_file.write(html_content)
