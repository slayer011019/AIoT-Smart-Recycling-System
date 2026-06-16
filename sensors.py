"""
Sensor access layer.

This module isolates real Raspberry Pi hardware code from mock behavior so the
same project can be tested on a laptop without GPIO libraries installed.
"""

import random
import time
from multiprocessing import Process, Queue
from typing import Optional, Tuple

import config


class SensorManager:
    """Reads ultrasonic distance and DHT temperature/humidity values."""

    def __init__(
        self,
        mock_mode: bool = config.MOCK_MODE,
        enable_ultrasonic: bool = True,
        enable_dht: bool = True,
    ):
        self.mock_mode = mock_mode
        self.enable_ultrasonic = enable_ultrasonic
        self.enable_dht = enable_dht
        self.lgpio = None
        self.gpio_handle = None
        self.dht_enabled = False

        if not self.mock_mode:
            self._setup_real_hardware()

    def _setup_real_hardware(self) -> None:
        """Initialize GPIO and DHT hardware, falling back gracefully on errors."""
        if self.enable_ultrasonic:
            self._setup_ultrasonic()
        if self.enable_dht:
            self._setup_dht()

    def _setup_ultrasonic(self) -> None:
        """Initialize HC-SR04 GPIO pins."""
        try:
            import lgpio

            self.lgpio = lgpio
            self.gpio_handle = lgpio.gpiochip_open(0)
            lgpio.gpio_claim_output(self.gpio_handle, config.ULTRASONIC_TRIG_PIN)
            lgpio.gpio_claim_input(self.gpio_handle, config.ULTRASONIC_ECHO_PIN)
            lgpio.gpio_write(self.gpio_handle, config.ULTRASONIC_TRIG_PIN, 0)
            time.sleep(0.2)
        except Exception as exc:
            print(f"[WARN] GPIO setup failed. Using mock sensor values. Error: {exc}")
            self.mock_mode = True
            self._close_lgpio()
            return

    def _setup_dht(self) -> None:
        """Initialize DHT temperature/humidity sensor."""
        self.dht_enabled = True

    def read_distance_cm(self) -> Optional[float]:
        """Return distance in centimeters, or None when a read fails."""
        if self.mock_mode or self.lgpio is None or self.gpio_handle is None:
            # Mostly idle distances, sometimes below threshold for demos.
            choices = [12.0, 15.5, 18.2, 25.0, 32.0, 45.0, 60.0]
            return round(random.choice(choices) + random.uniform(-1.0, 1.0), 1)

        errors = []
        for _ in range(5):
            try:
                distance_cm = self._read_distance_once()
                if 2.0 <= distance_cm <= 400.0:
                    return distance_cm
                errors.append(f"out of range: {distance_cm} cm")
            except Exception as exc:
                errors.append(str(exc))
            time.sleep(0.06)

        print(f"[WARN] Ultrasonic read failed: {'; '.join(errors)}")
        return None

    def _read_distance_once(self) -> float:
        """Read one HC-SR04 pulse and convert it to centimeters."""
        try:
            self.lgpio.gpio_write(self.gpio_handle, config.ULTRASONIC_TRIG_PIN, 0)
            time.sleep(0.00005)
            self.lgpio.gpio_write(self.gpio_handle, config.ULTRASONIC_TRIG_PIN, 1)
            time.sleep(0.00001)
            self.lgpio.gpio_write(self.gpio_handle, config.ULTRASONIC_TRIG_PIN, 0)

            timeout = time.monotonic() + 0.04
            while self.lgpio.gpio_read(self.gpio_handle, config.ULTRASONIC_ECHO_PIN) == 0:
                if time.monotonic() > timeout:
                    raise TimeoutError("ultrasonic echo start timeout")
            pulse_start = time.monotonic()

            timeout = time.monotonic() + 0.04
            while self.lgpio.gpio_read(self.gpio_handle, config.ULTRASONIC_ECHO_PIN) == 1:
                if time.monotonic() > timeout:
                    raise TimeoutError("ultrasonic echo end timeout")
            pulse_end = time.monotonic()

            return round((pulse_end - pulse_start) * 17150, 1)
        except Exception as exc:
            raise exc

    def read_temperature_humidity(self) -> Tuple[Optional[float], Optional[float]]:
        """Return (temperature Celsius, humidity percent)."""
        if self.mock_mode or not self.dht_enabled:
            temperature = round(random.uniform(21.0, 28.0), 1)
            humidity = round(random.uniform(35.0, 65.0), 1)
            return temperature, humidity

        try:
            return _read_dht_once_with_timeout(seconds=5)
        except Exception as exc:
            print(f"[WARN] DHT read failed: {exc}")
            return None, None

    def cleanup(self) -> None:
        """Release hardware resources when the program exits."""
        self._close_lgpio()

    def _close_lgpio(self) -> None:
        if self.lgpio is None or self.gpio_handle is None:
            return

        try:
            self.lgpio.gpio_free(self.gpio_handle, config.ULTRASONIC_TRIG_PIN)
        except Exception:
            pass
        try:
            self.lgpio.gpio_free(self.gpio_handle, config.ULTRASONIC_ECHO_PIN)
        except Exception:
            pass
        try:
            self.lgpio.gpiochip_close(self.gpio_handle)
        except Exception:
            pass
        self.gpio_handle = None


def _read_dht_once_with_timeout(seconds: int) -> Tuple[Optional[float], Optional[float]]:
    queue: Queue = Queue()
    process = Process(target=_read_dht_worker, args=(queue, config.DHT_SENSOR_TYPE))
    process.start()
    process.join(seconds)

    if process.is_alive():
        process.terminate()
        process.join(1)
        raise TimeoutError("DHT read timed out")

    if queue.empty():
        raise RuntimeError("DHT read returned no data")

    status, payload = queue.get()
    if status == "ok":
        return payload
    raise RuntimeError(payload)


def _read_dht_worker(queue: Queue, sensor_type: str) -> None:
    dht_device = None
    try:
        import adafruit_dht
        import board

        sensor_class = adafruit_dht.DHT11
        if sensor_type.upper() == "DHT22":
            sensor_class = adafruit_dht.DHT22
        dht_device = sensor_class(board.D4)
        queue.put(("ok", (dht_device.temperature, dht_device.humidity)))
    except Exception as exc:
        queue.put(("error", str(exc)))
    finally:
        if dht_device is not None:
            try:
                dht_device.exit()
            except Exception:
                pass
