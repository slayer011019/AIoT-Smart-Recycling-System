"""
Generate a local HTML dashboard from data/detection_log.csv.
"""

import csv
from collections import Counter
from html import escape
from pathlib import Path

import config


REPORT_FILE = Path("reports/dashboard.html")


def main() -> None:
    rows = read_rows(config.LOG_FILE)
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(build_dashboard_html(rows), encoding="utf-8")

    if rows:
        print(f"[DASHBOARD] Generated {REPORT_FILE} from {config.LOG_FILE}")
    else:
        print(f"[DASHBOARD] No CSV data found. Empty dashboard generated: {REPORT_FILE}")


def read_rows(csv_file: Path) -> list[dict]:
    if not csv_file.exists():
        return []

    try:
        with csv_file.open("r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except Exception as exc:
        print(f"[WARN] Could not read {csv_file}: {exc}")
        return []


def build_dashboard_html(rows: list[dict]) -> str:
    total = len(rows)
    label_counts = Counter(row.get("label", "unknown") or "unknown" for row in rows)
    avg_confidence = average_confidence(rows)
    anomaly_rows = [
        row for row in rows if row.get("anomaly_status", "NORMAL") not in {"", "NORMAL"}
    ]

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AIoT Recycling Dashboard</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; color: #1f2937; }}
    h1 {{ margin-bottom: 4px; }}
    .muted {{ color: #6b7280; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 20px 0; }}
    .card {{ border: 1px solid #d1d5db; border-radius: 8px; padding: 14px; }}
    .value {{ font-size: 28px; font-weight: 700; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
    th, td {{ border: 1px solid #d1d5db; padding: 8px; text-align: left; }}
    th {{ background: #f3f4f6; }}
    .bar {{ background: #e5e7eb; height: 12px; border-radius: 8px; overflow: hidden; }}
    .fill {{ background: #2563eb; height: 12px; }}
  </style>
</head>
<body>
  <h1>AIoT Smart Recycling Dashboard</h1>
  <p class="muted">Source: {escape(str(config.LOG_FILE))}</p>
  {empty_message(total)}
  <section class="grid">
    {metric_card("Total Detections", str(total))}
    {metric_card("Plastic", str(label_counts.get("plastic", 0)))}
    {metric_card("Can", str(label_counts.get("can", 0)))}
    {metric_card("Paper", str(label_counts.get("paper", 0)))}
    {metric_card("Unknown", str(label_counts.get("unknown", 0)))}
    {metric_card("Avg Confidence", f"{avg_confidence:.3f}" if total else "N/A")}
  </section>
  <h2>Class Ratio</h2>
  {ratio_section(label_counts, total)}
  <h2>Recent 10 Logs</h2>
  {table_for_rows(rows[-10:])}
  <h2>Anomaly Events</h2>
  {table_for_rows(anomaly_rows)}
</body>
</html>
"""


def average_confidence(rows: list[dict]) -> float:
    values = []
    for row in rows:
        try:
            values.append(float(row.get("confidence", 0)))
        except ValueError:
            pass
    return sum(values) / len(values) if values else 0.0


def metric_card(title: str, value: str) -> str:
    return f'<div class="card"><div class="muted">{escape(title)}</div><div class="value">{escape(value)}</div></div>'


def empty_message(total: int) -> str:
    if total:
        return ""
    return '<p>No detection log exists yet. Run demo mode or main.py to create CSV data.</p>'


def ratio_section(label_counts: Counter, total: int) -> str:
    if total == 0:
        return "<p>No class ratio available.</p>"

    lines = []
    for label in ["plastic", "can", "paper", "unknown"]:
        count = label_counts.get(label, 0)
        percent = (count / total) * 100
        lines.append(
            f"<p>{escape(label)}: {count} ({percent:.1f}%)</p>"
            f'<div class="bar"><div class="fill" style="width:{percent:.1f}%"></div></div>'
        )
    return "\n".join(lines)


def table_for_rows(rows: list[dict]) -> str:
    if not rows:
        return "<p>No rows to display.</p>"

    columns = [
        "timestamp",
        "distance",
        "label",
        "confidence",
        "temperature",
        "humidity",
        "instruction",
        "anomaly_status",
    ]
    header = "".join(f"<th>{escape(column)}</th>" for column in columns)
    body = []
    for row in rows:
        cells = "".join(f"<td>{escape(row.get(column, ''))}</td>" for column in columns)
        body.append(f"<tr>{cells}</tr>")
    return f"<table><thead><tr>{header}</tr></thead><tbody>{''.join(body)}</tbody></table>"


if __name__ == "__main__":
    main()
