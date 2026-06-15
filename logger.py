"""
CSV logger for recycling events.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

import config


FIELDNAMES = [
    "timestamp",
    "distance",
    "label",
    "confidence",
    "temperature",
    "humidity",
    "instruction",
    "anomaly_status",
]


class RecyclingLogger:
    """Appends detection results to a CSV file."""

    def __init__(self, log_file: Path = config.LOG_FILE):
        self.log_file = log_file
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_header()

    def _ensure_header(self) -> None:
        if not self.log_file.exists() or self.log_file.stat().st_size == 0:
            with self.log_file.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
                writer.writeheader()
            return

        with self.log_file.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            existing_fields = reader.fieldnames or []
            rows = list(reader)

        if all(field in existing_fields for field in FIELDNAMES):
            return

        with self.log_file.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                for field in FIELDNAMES:
                    row.setdefault(field, "")
                writer.writerow(row)

    def log_event(
        self,
        distance: Optional[float],
        label: str,
        confidence: float,
        temperature: Optional[float],
        humidity: Optional[float],
        instruction: str,
        anomaly_status: str = "NORMAL",
    ) -> None:
        row = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "distance": _format_optional(distance),
            "label": label,
            "confidence": f"{confidence:.3f}",
            "temperature": _format_optional(temperature),
            "humidity": _format_optional(humidity),
            "instruction": instruction,
            "anomaly_status": anomaly_status,
        }

        with self.log_file.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writerow(row)


def _format_optional(value: Optional[float]) -> str:
    if value is None:
        return ""
    return f"{value:.1f}"
