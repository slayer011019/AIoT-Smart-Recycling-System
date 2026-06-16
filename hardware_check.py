"""
Hardware checklist and component tests for Raspberry Pi deployment.
"""

import argparse
import shutil
import subprocess
import time

import config
from lcd_display import LCDDisplay
from sensors import SensorManager
from servo_control import ServoController


def main() -> None:
    args = parse_args()

    if not any(vars(args).values()):
        print("[INFO] No option selected. Use --pinmap or --all.")
        return

    if args.all or args.pinmap:
        print_pinmap()
    if args.all or args.i2c:
        check_i2c()
    if args.all or args.ultrasonic:
        check_ultrasonic()
    if args.all or args.dht:
        check_dht()
    if args.all or args.lcd:
        check_lcd()
    if args.all or args.servo:
        check_servo()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AIoT hardware check utility")
    parser.add_argument("--pinmap", action="store_true", help="print fixed pin map")
    parser.add_argument("--i2c", action="store_true", help="scan I2C bus for LCD address")
    parser.add_argument("--ultrasonic", action="store_true", help="read ultrasonic distance 5 times")
    parser.add_argument("--dht", action="store_true", help="read DHT temperature/humidity 5 times")
    parser.add_argument("--lcd", action="store_true", help='display "LCD TEST OK"')
    parser.add_argument("--servo", action="store_true", help="test servo pointer angles")
    parser.add_argument("--all", action="store_true", help="run all checks")
    return parser.parse_args()


def print_pinmap() -> None:
    print("\n[PINMAP] BCM and physical pin map")
    print("-" * 72)
    print(f"{'Device':<22} {'BCM':<8} {'Physical':<10} {'Wire'}")
    print("-" * 72)
    for name, info in config.PINMAP.items():
        print(f"{name:<22} GPIO{info['bcm']:<4} {info['physical']:<10} {info['wire']}")
    print("-" * 72)
    print("[WARN] HC-SR04 ECHO must use a 1k/2k voltage divider before GPIO24.")
    print("[WARN] Servo external 5V power is recommended. Connect external GND to Pi GND.")


def check_i2c() -> None:
    print("\n[I2C] Checking LCD I2C bus")
    if config.MOCK_MODE:
        print("[MOCK] Would run: i2cdetect -y 1")
        print("[MOCK] Expected LCD address candidates: 0x27 or 0x3f")
        return

    try:
        i2cdetect = shutil.which("i2cdetect") or "/usr/sbin/i2cdetect"
        result = subprocess.run(
            [i2cdetect, "-y", "1"],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        print(result.stdout)
        if result.returncode != 0:
            print(result.stderr)
            print_lcd_help()
        else:
            print("[I2C] Look for address 27 or 3f in the table.")
    except Exception as exc:
        print(f"[FAIL] i2cdetect could not run: {exc}")
        print_lcd_help()


def check_ultrasonic() -> None:
    print("\n[ULTRASONIC] Reading distance 5 times")
    sensors = SensorManager(enable_dht=False)
    try:
        for index in range(5):
            try:
                distance = sensors.read_distance_cm()
                print(f"[ULTRASONIC] #{index + 1}: {distance} cm")
            except Exception as exc:
                print(f"[FAIL] Ultrasonic read failed: {exc}")
                print_ultrasonic_help()
            time.sleep(0.5)
    finally:
        sensors.cleanup()


def check_dht() -> None:
    print("\n[DHT] Reading temperature/humidity 5 times")
    sensors = SensorManager(enable_ultrasonic=False)
    try:
        for index in range(5):
            try:
                temperature, humidity = sensors.read_temperature_humidity()
                print(f"[DHT] #{index + 1}: temperature={temperature}C humidity={humidity}%")
            except Exception as exc:
                print(f"[FAIL] DHT read failed: {exc}")
                print_dht_help()
            time.sleep(1.0)
    finally:
        sensors.cleanup()


def check_lcd() -> None:
    print("\n[LCD] Display test")
    lcd = LCDDisplay()
    try:
        lcd.show_message("LCD TEST OK", "AIoT Recycling")
        print("[LCD] If using real mode, check that LCD shows: LCD TEST OK")
        if config.MOCK_MODE:
            print("[MOCK] Real LCD access skipped because config.MOCK_MODE=True.")
    except Exception as exc:
        print(f"[FAIL] LCD test failed: {exc}")
        print_lcd_help()
    finally:
        lcd.cleanup()


def check_servo() -> None:
    print("\n[SERVO] Pointer test")
    servo = ServoController()
    try:
        if servo.mock_mode:
            print("[SERVO] Servo hardware unavailable; mock motion will be printed.")

        sequence = [
            ("HOME", config.SERVO_HOME_ANGLE),
            ("GENERAL", config.SERVO_POINTER_ANGLES["general"]),
            ("PLASTIC", config.SERVO_POINTER_ANGLES["plastic"]),
            ("BOTTLE", config.SERVO_POINTER_ANGLES["bottle"]),
            ("CAN", config.SERVO_POINTER_ANGLES["can"]),
            ("HOME", config.SERVO_HOME_ANGLE),
        ]
        for name, angle in sequence:
            print(f"[SERVO] Moving pointer to {name} angle={angle}")
            servo.move_to_angle(angle)
            time.sleep(0.3)
        print("[SERVO] Pointer test complete.")
    except Exception as exc:
        print(f"[FAIL] Servo test failed: {exc}")
        print_servo_help()
    finally:
        servo.cleanup()


def print_ultrasonic_help() -> None:
    print("[CHECK] TRIG=GPIO23 physical 16.")
    print("[CHECK] ECHO=GPIO24 physical 18 through 1k/2k voltage divider.")
    print("[CHECK] Confirm VCC, GND, and that Pi power was off while wiring.")


def print_lcd_help() -> None:
    print("[CHECK] Enable I2C in raspi-config.")
    print("[CHECK] SDA=GPIO2 physical 3, SCL=GPIO3 physical 5.")
    print("[CHECK] Confirm LCD address is 0x27 or 0x3f.")


def print_dht_help() -> None:
    print("[CHECK] DATA=GPIO4 physical 7.")
    print("[CHECK] Use 3.3V VCC and confirm pull-up resistor/module board.")


def print_servo_help() -> None:
    print("[CHECK] Servo signal=GPIO18 physical 12.")
    print("[CHECK] Use external 5V power if possible.")
    print("[CHECK] External power GND and Raspberry Pi GND must be common.")


if __name__ == "__main__":
    main()
