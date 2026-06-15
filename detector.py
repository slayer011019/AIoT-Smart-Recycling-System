"""
YOLO based trash detector.

In real mode this module loads an Ultralytics YOLO model. In mock mode it
classifies from the image filename so demos work without ML dependencies.
"""

from pathlib import Path
from typing import Tuple

import config


class TrashDetector:
    """Classifies a trash image into plastic, can, paper, or unknown."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.model = None

        if not self.mock_mode:
            self._load_model()

    def _load_model(self) -> None:
        try:
            from ultralytics import YOLO

            self.model = YOLO(config.YOLO_MODEL_PATH)
        except Exception as exc:
            print(f"[WARN] YOLO model load failed. Using mock detector. Error: {exc}")
            self.mock_mode = True
            self.model = None

    def classify(self, image_path: Path) -> Tuple[str, float]:
        """Return (label, confidence) for the captured image."""
        if self.mock_mode or self.model is None:
            return self._classify_mock(image_path)

        try:
            results = self.model(str(image_path), conf=config.YOLO_CONFIDENCE_THRESHOLD)
            best_label = "unknown"
            best_confidence = 0.0

            for result in results:
                for box in result.boxes:
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.model.names.get(class_id, "unknown")
                    mapped_label = map_to_project_label(class_name)

                    if confidence > best_confidence:
                        best_label = mapped_label
                        best_confidence = confidence

            return best_label, round(best_confidence, 3)
        except Exception as exc:
            print(f"[WARN] YOLO inference failed: {exc}")
            return "unknown", 0.0

    def _classify_mock(self, image_path: Path) -> Tuple[str, float]:
        name = image_path.name.lower()
        if "plastic" in name or "bottle" in name:
            return "plastic", 0.91
        if "can" in name or "metal" in name:
            return "can", 0.88
        if "paper" in name or "cardboard" in name or "book" in name:
            return "paper", 0.86
        return "unknown", 0.50


def map_to_project_label(raw_label: str) -> str:
    """Map a raw model class name to this project's four output labels."""
    normalized = raw_label.strip().lower()
    return config.CLASS_MAPPING.get(normalized, "unknown")
