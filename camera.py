"""
Camera capture support.

Real mode uses PiCamera2 when available, then falls back to a USB camera via
OpenCV. Mock mode returns an image from sample_images or creates a placeholder.
"""

import shutil
import time
from pathlib import Path

import config


class CameraManager:
    """Captures images for trash classification."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE, sample_image: str | None = None):
        self.mock_mode = mock_mode
        self.sample_image = Path(sample_image) if sample_image else None
        self.picamera2 = None
        config.CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
        config.SAMPLE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

        if not self.mock_mode and self.sample_image is None and config.USE_PICAMERA2:
            self._setup_picamera2()

    def capture_image(self) -> Path:
        """Capture and return the path of an image file."""
        if self.sample_image is not None:
            if self.sample_image.exists():
                return self.sample_image
            print(f"[WARN] Sample image not found: {self.sample_image}. Falling back to mock capture.")

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_path = config.CAPTURE_DIR / f"capture_{timestamp}.jpg"

        if self.mock_mode:
            return self._capture_mock(output_path)

        try:
            if config.USE_PICAMERA2:
                return self._capture_picamera2(output_path)
        except Exception as exc:
            print(f"[WARN] PiCamera2 capture failed, trying USB camera. Error: {exc}")

        try:
            return self._capture_usb_camera(output_path)
        except Exception as exc:
            print(f"[WARN] Real camera capture failed, using mock image. Error: {exc}")
            return self._capture_mock(output_path)

    def _capture_picamera2(self, output_path: Path) -> Path:
        if self.picamera2 is None:
            self._setup_picamera2()
        if self.picamera2 is None:
            raise RuntimeError("PiCamera2 is not available")

        self.picamera2.capture_file(str(output_path))
        return output_path

    def _setup_picamera2(self) -> None:
        try:
            from picamera2 import Picamera2

            self.picamera2 = Picamera2()
            self.picamera2.configure(
                self.picamera2.create_still_configuration(
                    main={"size": config.CAMERA_STILL_SIZE}
                )
            )
            self.picamera2.start()
            time.sleep(config.CAMERA_WARMUP_SECONDS)
            print(f"[CAMERA] Picamera2 ready size={config.CAMERA_STILL_SIZE}")
        except Exception as exc:
            print(f"[WARN] PiCamera2 setup failed. Error: {exc}")
            self.picamera2 = None

    def cleanup(self) -> None:
        if self.picamera2 is not None:
            try:
                self.picamera2.stop()
                self.picamera2.close()
            except Exception:
                pass
            finally:
                self.picamera2 = None

    def _capture_usb_camera(self, output_path: Path) -> Path:
        import cv2

        cap = cv2.VideoCapture(config.USB_CAMERA_INDEX)
        if not cap.isOpened():
            raise RuntimeError("USB camera could not be opened")

        ok, frame = cap.read()
        cap.release()
        if not ok:
            raise RuntimeError("USB camera frame read failed")

        cv2.imwrite(str(output_path), frame)
        return output_path

    def _capture_mock(self, output_path: Path) -> Path:
        sample_files = sorted(
            path
            for path in config.SAMPLE_IMAGES_DIR.iterdir()
            if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )

        if sample_files:
            source = sample_files[int(time.time()) % len(sample_files)]
            mock_path = config.CAPTURE_DIR / f"mock_{source.name}"
            shutil.copy(source, mock_path)
            return mock_path

        # Minimal valid placeholder file. The mock detector only needs a path.
        placeholder = config.CAPTURE_DIR / "mock_plastic_bottle.jpg"
        placeholder.write_bytes(b"mock image placeholder for AIoT demo\n")
        return placeholder
