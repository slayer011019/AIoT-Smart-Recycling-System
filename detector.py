"""
YOLO based trash detector.

In real mode this module loads an Ultralytics YOLO model. In mock mode it
classifies from the image filename so demos work without ML dependencies.
"""

from pathlib import Path
from typing import Tuple

import config


class TrashDetector:
    """Classifies a trash image into general, plastic, bottle, can, or unknown."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.model = None
        self.model_path = config.YOLO_MODEL_PATH
        self.last_raw_label = "unknown"

        if not self.mock_mode:
            self._load_model()

    def _load_model(self) -> None:
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Trash model not found at {self.model_path}. "
                    "Place your trained trash-classification weights there "
                    "or set TRASH_MODEL_PATH."
                )
            from ultralytics import YOLO

            self.model = YOLO(str(self.model_path))
        except Exception as exc:
            print(f"[ERROR] Trash model load failed: {exc}")
            raise

    def classify(self, image_path: Path) -> Tuple[str, float]:
        """Return (label, confidence) for the captured image."""
        if self.mock_mode or self.model is None:
            return self._classify_mock(image_path)

        try:
            results = self.model(
                str(image_path),
                conf=config.YOLO_CONFIDENCE_THRESHOLD,
                imgsz=config.YOLO_IMAGE_SIZE,
            )
            best_label = "unknown"
            best_raw_label = "unknown"
            best_confidence = 0.0

            for result in results:
                for box in result.boxes:
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.model.names.get(class_id, "unknown")
                    mapped_label = map_to_project_label(class_name)
                    print(f"[YOLO] raw={class_name} conf={confidence:.3f} mapped={mapped_label}")

                    if confidence > best_confidence:
                        best_label = mapped_label
                        best_raw_label = class_name
                        best_confidence = confidence

            self.last_raw_label = best_raw_label
            return best_label, round(best_confidence, 3)
        except Exception as exc:
            print(f"[WARN] YOLO inference failed: {exc}")
            self.last_raw_label = "unknown"
            return "unknown", 0.0

    def _classify_mock(self, image_path: Path) -> Tuple[str, float]:
        name = image_path.name.lower()
        if "plastic" in name or "pet" in name:
            self.last_raw_label = "plastic"
            return "plastic", 0.91
        if "glass" in name or "bottle" in name:
            self.last_raw_label = "brown-glass"
            return "bottle", 0.90
        if "can" in name or "metal" in name:
            self.last_raw_label = "metal"
            return "can", 0.88
        if "paper" in name or "cardboard" in name or "book" in name:
            self.last_raw_label = "paper"
            return "general", 0.86
        self.last_raw_label = "unknown"
        return "unknown", 0.50


def map_to_project_label(raw_label: str) -> str:
    """Map a raw model class name to this project's four output labels."""
    normalized = str(raw_label).strip().lower().replace("-", "_").replace(" ", "_")
    return config.CLASS_MAPPING.get(normalized, "unknown")
