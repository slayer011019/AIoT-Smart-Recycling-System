"""
Simple module-by-module test runner.

Run:
    python test_modules.py
"""

import config
import anomaly
from camera import CameraManager
from detector import TrashDetector
from lcd_display import LCDDisplay
from logger import RecyclingLogger
from sensors import SensorManager
from servo_control import ServoController


def test_sensors() -> None:
    sensors = SensorManager(mock_mode=True)
    print("[TEST] Distance:", sensors.read_distance_cm())
    print("[TEST] Temperature/Humidity:", sensors.read_temperature_humidity())
    sensors.cleanup()


def test_camera() -> None:
    camera = CameraManager(mock_mode=True)
    image_path = camera.capture_image()
    print("[TEST] Captured mock image:", image_path)


def test_detector() -> None:
    detector = TrashDetector(mock_mode=True)
    for filename in ["plastic_bottle.jpg", "can.jpg", "paper_box.jpg", "other.jpg"]:
        label, confidence = detector.classify(config.SAMPLE_IMAGES_DIR / filename)
        print(f"[TEST] {filename}: {label}, {confidence}")


def test_lcd() -> None:
    lcd = LCDDisplay(mock_mode=True)
    lcd.show_message("Detected: plastic", "Bin: Plastic")
    lcd.cleanup()


def test_servo() -> None:
    servo = ServoController(mock_mode=True)
    for label in ["plastic", "can", "paper", "unknown"]:
        servo.activate_for_label(label)
    servo.cleanup()


def test_logger() -> None:
    logger = RecyclingLogger()
    logger.log_event(
        distance=15.2,
        label="plastic",
        confidence=0.91,
        temperature=24.5,
        humidity=48.0,
        instruction=config.INSTRUCTIONS["plastic"],
        anomaly_status="NORMAL",
    )
    print("[TEST] CSV log written:", config.LOG_FILE)


def test_anomaly() -> None:
    print("[TEST] Anomaly normal:", anomaly.get_anomaly_status(24.0, 45.0, 30.0))
    print("[TEST] Anomaly warning:", anomaly.get_anomaly_status(24.0, 85.0, 30.0))


if __name__ == "__main__":
    print("[TEST] Running module tests in mock mode")
    test_sensors()
    test_camera()
    test_detector()
    test_lcd()
    test_servo()
    test_logger()
    test_anomaly()
    print("[TEST] Done")
