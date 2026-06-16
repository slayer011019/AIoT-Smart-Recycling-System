"""
Servo pointer control for recycling direction.

The SG90 servo is used as a pointer arrow, not as a lid opener.
Servo VCC should use external 5V power.
External power GND must be connected to Raspberry Pi GND.
Servo signal uses BCM GPIO18, physical pin 12.
"""

import time

import config


try:
    from gpiozero import AngularServo
    from gpiozero.pins.lgpio import LGPIOFactory
except Exception:
    AngularServo = None
    LGPIOFactory = None


def clamp_angle(angle) -> int:
    """Clamp servo angle to the SG90-safe 0-180 degree range."""
    return max(0, min(180, int(angle)))


def normalize_label(label) -> str:
    if label is None:
        return "unknown"
    key = str(label).strip().lower().replace("-", "_").replace(" ", "_")
    return config.SERVO_LABEL_ALIASES.get(key, "unknown")


def angle_for_label(label: str) -> int:
    normalized = normalize_label(label)
    angle = config.SERVO_POINTER_ANGLES.get(normalized, config.SERVO_HOME_ANGLE)
    return clamp_angle(angle)


class ServoController:
    """Moves an SG90 arrow pointer to the classified recycling category."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.servo = None

        if not self.mock_mode and config.SERVO_ENABLED:
            self._setup_real_servo()

    def _setup_real_servo(self) -> None:
        if AngularServo is None or LGPIOFactory is None:
            print(
                "[SERVO ERROR] gpiozero.AngularServo is not available. "
                "Install python3-gpiozero and python3-lgpio."
            )
            self.mock_mode = True
            return

        try:
            self.servo = AngularServo(
                config.SERVO_PIN,
                min_angle=0,
                max_angle=180,
                min_pulse_width=0.0005,
                max_pulse_width=0.0025,
                pin_factory=LGPIOFactory(),
            )
            self.servo.angle = config.SERVO_HOME_ANGLE
        except Exception as exc:
            print(f"[SERVO ERROR] Servo setup failed. Using mock output. Error: {exc}")
            self.mock_mode = True
            self.servo = None

    def angle_for_label(self, label: str) -> int:
        return angle_for_label(label)

    def move_to_angle(self, angle: int) -> bool:
        angle = clamp_angle(angle)

        if not config.SERVO_ENABLED:
            print("[SERVO] Disabled in config.")
            return False

        if self.mock_mode or self.servo is None:
            print(f"[SERVO MOCK] move_to_angle angle={angle}")
            time.sleep(0.1)
            return True

        try:
            self.servo.angle = angle
            time.sleep(config.SERVO_HOLD_SECONDS)
            return True
        except Exception as exc:
            print(f"[SERVO ERROR] Failed to move servo to angle={angle}: {exc}")
            return False

    def point_to_label(self, label: str) -> bool:
        normalized = normalize_label(label)
        angle = angle_for_label(label)

        if self.mock_mode or self.servo is None:
            print(f"[SERVO MOCK] label={label} normalized={normalized} angle={angle}")
            return True

        print(f"[SERVO] Moving pointer to {normalized} angle={angle}")
        return self.move_to_angle(angle)

    def center(self) -> bool:
        return self.move_to_angle(config.SERVO_HOME_ANGLE)

    def home(self) -> bool:
        return self.center()

    def activate_for_label(self, label: str) -> None:
        """Backward-compatible alias for the pointer behavior."""
        self.point_to_label(label)

    def cleanup(self) -> None:
        if self.servo is not None:
            try:
                self.servo.close()
            except Exception as exc:
                print(f"[SERVO WARN] cleanup failed: {exc}")
            finally:
                self.servo = None


_controller = None


def _get_controller() -> ServoController:
    global _controller
    if _controller is None:
        _controller = ServoController()
    return _controller


def move_to_angle(angle: int) -> bool:
    return _get_controller().move_to_angle(angle)


def point_to_label(label: str) -> bool:
    return _get_controller().point_to_label(label)


def center() -> bool:
    return _get_controller().center()


def home() -> bool:
    return _get_controller().home()


def cleanup() -> None:
    global _controller
    if _controller is not None:
        _controller.cleanup()
        _controller = None
