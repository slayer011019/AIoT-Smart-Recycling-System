"""
Sensor access layer.

This module isolates real Raspberry Pi hardware code from mock behavior so the
same project can be tested on a laptop without GPIO libraries installed.
"""

import random
import time
from typing import Optional, Tuple

import config


class SensorManager:
    """Reads ultrasonic distance and DHT temperature/humidity values."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.gpio = None
        self.dht_device = None

        if not self.mock_mode:
            self._setup_real_hardware()

    def _setup_real_hardware(self) -> None:
        """Initialize GPIO and DHT hardware, falling back gracefully on errors."""
        try:
            import RPi.GPIO as GPIO

            self.gpio = GPIO
            self.gpio.setmode(GPIO.BCM)
            self.gpio.setup(config.ULTRASONIC_TRIG_PIN, GPIO.OUT)
            self.gpio.setup(config.ULTRASONIC_ECHO_PIN, GPIO.IN)
            self.gpio.output(config.ULTRASONIC_TRIG_PIN, False)
            time.sleep(0.2)
        except Exception as exc:
            print(f"[WARN] GPIO setup failed. Using mock sensor values. Error: {exc}")
            self.mock_mode = True
            self.gpio = None
            return

        try:
            import adafruit_dht
            import board

            sensor_class = adafruit_dht.DHT11
            if config.DHT_SENSOR_TYPE.upper() == "DHT22":
                sensor_class = adafruit_dht.DHT22
            self.dht_device = sensor_class(board.D4)
        except Exception as exc:
            print(f"[WARN] DHT setup failed. DHT reads will use mock values. Error: {exc}")
            self.dht_device = None

    def read_distance_cm(self) -> Optional[float]:
        """Return distance in centimeters, or None when a read fails."""
        if self.mock_mode or self.gpio is None:
            # Mostly idle distances, sometimes below threshold for demos.
            choices = [12.0, 15.5, 18.2, 25.0, 32.0, 45.0, 60.0]
            return round(random.choice(choices) + random.uniform(-1.0, 1.0), 1)

        try:
            self.gpio.output(config.ULTRASONIC_TRIG_PIN, False)
            time.sleep(0.05)

            self.gpio.output(config.ULTRASONIC_TRIG_PIN, True)
            time.sleep(0.00001)
            self.gpio.output(config.ULTRASONIC_TRIG_PIN, False)

            timeout = time.time() + 0.04
            pulse_start = time.time()
            while self.gpio.input(config.ULTRASONIC_ECHO_PIN) == 0:
                pulse_start = time.time()
                if pulse_start > timeout:
                    raise TimeoutError("ultrasonic echo start timeout")

            timeout = time.time() + 0.04
            pulse_end = time.time()
            while self.gpio.input(config.ULTRASONIC_ECHO_PIN) == 1:
                pulse_end = time.time()
                if pulse_end > timeout:
                    raise TimeoutError("ultrasonic echo end timeout")

            pulse_duration = pulse_end - pulse_start
            distance_cm = pulse_duration * 17150
            return round(distance_cm, 1)
        except Exception as exc:
            print(f"[WARN] Ultrasonic read failed: {exc}")
            return None

    def read_temperature_humidity(self) -> Tuple[Optional[float], Optional[float]]:
        """Return (temperature Celsius, humidity percent)."""
        if self.mock_mode or self.dht_device is None:
            temperature = round(random.uniform(21.0, 28.0), 1)
            humidity = round(random.uniform(35.0, 65.0), 1)
            return temperature, humidity

        try:
            return self.dht_device.temperature, self.dht_device.humidity
        except Exception as exc:
            print(f"[WARN] DHT read failed: {exc}")
            return None, None

    def cleanup(self) -> None:
        """Release hardware resources when the program exits."""
        if self.dht_device is not None:
            try:
                self.dht_device.exit()
            except Exception:
                pass

        if self.gpio is not None:
            try:
                self.gpio.cleanup()
            except Exception:
                pass
