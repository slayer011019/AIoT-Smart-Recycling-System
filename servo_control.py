"""
Servo control for sorting bin lids.

Mock mode prints the intended motion. Real mode uses GPIO18 PWM.
"""

import time

import config


class ServoController:
    """Opens a label-specific lid angle, then returns to closed position."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.gpio = None
        self.pwm = None

        if not self.mock_mode and config.SERVO_ENABLED:
            self._setup_real_servo()

    def _setup_real_servo(self) -> None:
        try:
            import RPi.GPIO as GPIO

            self.gpio = GPIO
            self.gpio.setmode(GPIO.BCM)
            self.gpio.setup(config.SERVO_SIGNAL_PIN, GPIO.OUT)
            self.pwm = GPIO.PWM(config.SERVO_SIGNAL_PIN, 50)
            self.pwm.start(0)
        except Exception as exc:
            print(f"[WARN] Servo setup failed. Using mock servo. Error: {exc}")
            self.mock_mode = True
            self.gpio = None
            self.pwm = None

    def activate_for_label(self, label: str) -> None:
        """Open the bin lid associated with the detected label."""
        if not config.SERVO_ENABLED:
            print("[SERVO] Disabled in config.")
            return

        angle = config.SERVO_ANGLES.get(label, config.SERVO_ANGLES["unknown"])

        if self.mock_mode or self.pwm is None:
            print(f"[SERVO] Simulate lid open for '{label}' at {angle} degrees.")
            time.sleep(0.2)
            print("[SERVO] Simulate lid close.")
            return

        try:
            self._set_angle(angle)
            time.sleep(config.SERVO_OPEN_SECONDS)
            self._set_angle(config.SERVO_CLOSED_ANGLE)
            time.sleep(0.5)
            self.pwm.ChangeDutyCycle(0)
        except Exception as exc:
            print(f"[WARN] Servo move failed: {exc}")

    def _set_angle(self, angle: float) -> None:
        # Standard hobby servo approximation: 0 deg ~= 2.5%, 180 deg ~= 12.5%.
        duty_cycle = 2.5 + (float(angle) / 18.0)
        self.pwm.ChangeDutyCycle(duty_cycle)

    def cleanup(self) -> None:
        if self.pwm is not None:
            try:
                self.pwm.stop()
            except Exception:
                pass
        if self.gpio is not None:
            try:
                self.gpio.cleanup(config.SERVO_SIGNAL_PIN)
            except Exception:
                pass
