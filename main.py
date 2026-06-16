"""Main application loop for the AIoT Smart Recycling System."""

import argparse
from collections import Counter
import time

import anomaly
import config
from camera import CameraManager
from detector import TrashDetector
from lcd_display import LCDDisplay
from logger import RecyclingLogger
from sensors import SensorManager
from servo_control import ServoController


def main() -> None:
    args = parse_args()
    print_banner()

    sensors = SensorManager()
    camera = CameraManager(sample_image=args.sample_image)
    detector = TrashDetector()
    lcd = LCDDisplay()
    servo = ServoController()
    logger = RecyclingLogger()

    lcd.show_message("AIoT Recycling", "Ready")
    print("[READY] AIoT Smart Recycling System")
    print(f"[MODE] {'MOCK' if config.MOCK_MODE else 'REAL'}")
    print(f"[CONFIG] threshold={config.DETECTION_DISTANCE_CM}cm interval={args.interval}s")
    if args.force_detect:
        print("[DEMO] force-detect enabled")
    if args.sample_image:
        print(f"[DEMO] sample-image={args.sample_image}")

    event_count = 0
    try:
        while True:
            distance = safe_read_distance(sensors)
            if args.force_detect:
                distance = 13.2
            temperature, humidity = safe_read_dht(sensors)
            anomaly_status = anomaly.get_anomaly_status(
                temperature=temperature,
                humidity=humidity,
                distance=distance,
            )

            detected = args.force_detect or (
                distance is not None and distance < config.DETECTION_DISTANCE_CM
            )

            if detected:
                handle_detection(
                    distance=distance,
                    temperature=temperature,
                    humidity=humidity,
                    anomaly_status=anomaly_status,
                    camera=camera,
                    detector=detector,
                    lcd=lcd,
                    servo=servo,
                    logger=logger,
                    votes=args.votes,
                )
                event_count += 1
                if args.once or (args.max_events is not None and event_count >= args.max_events):
                    print(f"[DONE] Completed {event_count} detection event(s).")
                    break
                time.sleep(config.DETECTION_COOLDOWN_SECONDS)
            else:
                show_idle_status(distance, temperature, humidity, anomaly_status, lcd)
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Keyboard interrupt received. Shutting down.")
    finally:
        sensors.cleanup()
        camera.cleanup()
        lcd.cleanup()
        servo.cleanup()
        print("[SYSTEM] Cleanup complete.")


def handle_detection(
    distance,
    temperature,
    humidity,
    anomaly_status,
    camera,
    detector,
    lcd,
    servo,
    logger,
    votes=1,
) -> None:
    """Run capture, classification, display, servo, and logging for one item."""
    print("\n" + "=" * 56)
    print(f"[DETECTED] distance={format_value(distance, 'cm')}")
    print(f"[ENV] Temp={format_value(temperature, 'C')} Humidity={format_value(humidity, '%')}")
    print(f"[ANOMALY] {anomaly_status}")

    label, confidence, raw_label, image_path = classify_with_votes(camera, detector, votes)
    instruction = config.INSTRUCTIONS.get(label, config.INSTRUCTIONS["unknown"])
    display_label = display_name(label)
    lcd_line1, lcd_line2 = lcd_message(label)
    print(f"[YOLO] raw_label={raw_label} label={label} confidence={confidence:.3f}")
    print(f"[LCD] {lcd_line1} / {lcd_line2}")

    if anomaly_status != anomaly.NORMAL:
        lcd.show_message(f"Warning: {display_label}", anomaly_status)
    else:
        lcd.show_message(lcd_line1, lcd_line2)

    try:
        pointer_angle = servo.angle_for_label(label)
        print(f"[SERVO] Point to {bin_name(label)} angle={pointer_angle}")
        servo.point_to_label(label)
    except Exception as exc:
        print(f"[SERVO WARN] pointer update failed: {exc}")

    logger.log_event(
        distance=distance,
        label=label,
        confidence=confidence,
        temperature=temperature,
        humidity=humidity,
        instruction=instruction,
        anomaly_status=anomaly_status,
    )
    print(f"[LOG] saved to {config.LOG_FILE}")
    print("=" * 56 + "\n")


def classify_with_votes(camera, detector, votes: int):
    """Capture and classify one or more frames, then majority-vote the label."""
    vote_count = max(1, int(votes or 1))
    results = []

    for index in range(vote_count):
        image_path = camera.capture_image()
        print(f"[CAMERA] vote {index + 1}/{vote_count} captured image: {image_path}")

        label, confidence = detector.classify(image_path)
        raw_label = getattr(detector, "last_raw_label", "unknown")
        print(
            f"[VOTE] #{index + 1}: raw={raw_label} "
            f"mapped={label} confidence={confidence:.3f}"
        )
        results.append(
            {
                "label": label,
                "confidence": confidence,
                "raw_label": raw_label,
                "image_path": image_path,
            }
        )

    if len(results) == 1:
        result = results[0]
        return result["label"], result["confidence"], result["raw_label"], result["image_path"]

    counts = Counter(result["label"] for result in results)

    def vote_rank(result):
        return counts[result["label"]], result["confidence"]

    winner = max(results, key=vote_rank)
    print(
        f"[VOTE] final={winner['label']} count={counts[winner['label']]}/{vote_count} "
        f"raw={winner['raw_label']} confidence={winner['confidence']:.3f}"
    )
    return (
        winner["label"],
        winner["confidence"],
        winner["raw_label"],
        winner["image_path"],
    )


def show_idle_status(distance, temperature, humidity, anomaly_status, lcd) -> None:
    print(
        "[IDLE] "
        f"Temp={format_value(temperature, 'C')} "
        f"Humidity={format_value(humidity, '%')} "
        f"Distance={format_value(distance, 'cm')} "
        f"Anomaly={anomaly_status}"
    )
    if anomaly_status != anomaly.NORMAL:
        lcd.show_message("Idle Warning", anomaly_status)
    else:
        lcd.show_message("Idle - Ready", f"T:{format_value(temperature, 'C')} H:{format_value(humidity, '%')}")


def safe_read_distance(sensors):
    try:
        return sensors.read_distance_cm()
    except Exception as exc:
        print(f"[WARN] Distance read crashed but loop continues: {exc}")
        return None


def safe_read_dht(sensors):
    try:
        return sensors.read_temperature_humidity()
    except Exception as exc:
        print(f"[WARN] DHT read crashed but loop continues: {exc}")
        return None, None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AIoT Smart Recycling System demo and runtime loop"
    )
    parser.add_argument("--once", action="store_true", help="run one detection event and exit")
    parser.add_argument("--max-events", type=int, help="exit after N detection events")
    parser.add_argument(
        "--interval",
        type=float,
        default=config.LOOP_DELAY_SECONDS,
        help="idle loop delay in seconds",
    )
    parser.add_argument(
        "--force-detect",
        action="store_true",
        help="run detection regardless of ultrasonic distance",
    )
    parser.add_argument(
        "--sample-image",
        help="use a specific mock sample image path for camera capture",
    )
    parser.add_argument(
        "--votes",
        type=int,
        default=1,
        help="capture and classify N frames per detection, then majority vote",
    )
    return parser.parse_args()


def format_value(value, unit: str) -> str:
    if value is None:
        return "N/A"
    return f"{value:.1f}{unit}"


def bin_name(label: str) -> str:
    return {
        "general": "일반쓰레기",
        "plastic": "플라스틱류",
        "bottle": "병류",
        "can": "캔/고철류",
        "unknown": "인식불가",
    }.get(label, "인식불가")


def display_name(label: str) -> str:
    return {
        "general": "일반쓰레기",
        "plastic": "플라스틱류",
        "bottle": "병류",
        "can": "캔/고철류",
        "unknown": "인식불가",
    }.get(label, "인식불가")


def lcd_message(label: str):
    if getattr(config, "LCD_USE_ASCII_MESSAGES", False):
        return config.LCD_ASCII_MESSAGES.get(label, config.LCD_ASCII_MESSAGES["unknown"])
    return config.LCD_MESSAGES.get(label, config.LCD_MESSAGES["unknown"])


def print_banner() -> None:
    print("=" * 56)
    print(" AIoT Smart Recycling System")
    print(" Raspberry Pi 4/5 + YOLO + Sensors")
    print("=" * 56)


if __name__ == "__main__":
    main()
