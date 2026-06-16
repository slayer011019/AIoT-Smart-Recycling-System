"""
Global configuration for the AIoT Smart Recycling System.

Change MOCK_MODE to False on Raspberry Pi after wiring the sensors and
installing the hardware-specific Python libraries.
"""

import os
from pathlib import Path


# ---------------------------------------------------------------------------
# Runtime mode
# ---------------------------------------------------------------------------

# True: runs on Mac/Windows/Linux without GPIO, camera, LCD, or DHT hardware.
# False: tries to use Raspberry Pi GPIO, DHT, LCD, camera, and servo hardware.
MOCK_MODE = False


# ---------------------------------------------------------------------------
# Fixed GPIO pin map (BCM numbering, with physical pin references)
# ---------------------------------------------------------------------------

ULTRASONIC_TRIG_PIN = 23
ULTRASONIC_ECHO_PIN = 24
DHT_DATA_PIN = 4
LCD_SDA_PIN = 2
LCD_SCL_PIN = 3
SERVO_SIGNAL_PIN = 18

PINMAP = {
    "Ultrasonic TRIG": {"bcm": 23, "physical": 16, "wire": "Yellow"},
    "Ultrasonic ECHO": {"bcm": 24, "physical": 18, "wire": "Orange"},
    "DHT DATA": {"bcm": 4, "physical": 7, "wire": "Green"},
    "I2C LCD SDA": {"bcm": 2, "physical": 3, "wire": "Blue"},
    "I2C LCD SCL": {"bcm": 3, "physical": 5, "wire": "Purple"},
    "Servo Signal": {"bcm": 18, "physical": 12, "wire": "White"},
}


# ---------------------------------------------------------------------------
# Sensor and loop settings
# ---------------------------------------------------------------------------

DETECTION_DISTANCE_CM = 20.0
LOOP_DELAY_SECONDS = 2.0
DETECTION_COOLDOWN_SECONDS = 3.0
DHT_SENSOR_TYPE = "DHT11"  # "DHT11" or "DHT22"


# ---------------------------------------------------------------------------
# Camera and model settings
# ---------------------------------------------------------------------------

USE_PICAMERA2 = True
USB_CAMERA_INDEX = 0
CAMERA_STILL_SIZE = (1280, 720)
CAMERA_WARMUP_SECONDS = 0.5
CAPTURE_DIR = Path("captures")
SAMPLE_IMAGES_DIR = Path("sample_images")
MODEL_DIR = Path("models")
TRASH_MODEL_PATH = Path(os.getenv("TRASH_MODEL_PATH", str(MODEL_DIR / "trash-best.pt")))
# Backward-compatible alias used by the detector module.
YOLO_MODEL_PATH = TRASH_MODEL_PATH
YOLO_CONFIDENCE_THRESHOLD = 0.25
YOLO_IMAGE_SIZE = 320


# ---------------------------------------------------------------------------
# LCD and logging
# ---------------------------------------------------------------------------

LCD_I2C_ADDRESS = 0x27
LCD_COLUMNS = 16
LCD_ROWS = 2
LCD_CLEAR_ON_EXIT = False
LCD_USE_ASCII_MESSAGES = True
LOG_FILE = Path("data/detection_log.csv")


# ---------------------------------------------------------------------------
# Classification mapping
# ---------------------------------------------------------------------------

INSTRUCTIONS = {
    "general": "내용물 비우고 일반쓰레기로",
    "plastic": "테이크아웃컵 제외, 음료는 비우고 버려주세요",
    "bottle": "내용물 비우고 버려주세요",
    "can": "내용물 비우고 캔류로",
    "unknown": "다시 가까이 대주세요",
}

LCD_MESSAGES = {
    "general": ("일반쓰레기", "내용물 비우고 일반쓰레기로"),
    "plastic": ("플라스틱류", "테이크아웃컵 제외, 음료는 비우고 버려주세요"),
    "bottle": ("병류", "내용물 비우고 버려주세요"),
    "can": ("캔/고철류", "내용물 비우고 캔류로"),
    "unknown": ("인식불가", "다시 가까이 대주세요"),
}

LCD_ASCII_MESSAGES = {
    "general": ("GENERAL WASTE", "EMPTY CONTENTS"),
    "plastic": ("PLASTIC", "EMPTY DRINK"),
    "bottle": ("BOTTLE", "EMPTY CONTENTS"),
    "can": ("CAN / METAL", "EMPTY CAN"),
    "unknown": ("UNKNOWN", "TRY AGAIN"),
}

# Map trash-model class names to the four evaluation labels used by this
# project: general, plastic, bottle, can. Unknown is reserved for classes not
# covered by the evaluation rubric or for no-detection cases.
CLASS_MAPPING = {
    "plastic": "plastic",
    "brown_glass": "bottle",
    "green_glass": "bottle",
    "white_glass": "bottle",
    "metal": "can",
    "battery": "general",
    "biological": "general",
    "cardboard": "general",
    "clothes": "general",
    "paper": "general",
    "shoes": "general",
    "trash": "general",
    "unknown": "unknown",
    "none": "unknown",
}


# Servo pointer configuration.
# Servo VCC should use external 5V power.
# External power GND must be connected to Raspberry Pi GND.
# Servo signal uses BCM GPIO18, physical pin 12.
# Physical arrow direction may require calibration.
SERVO_ENABLED = True
SERVO_PIN = SERVO_SIGNAL_PIN
SERVO_MODE = "pointer"
SERVO_HOME_ANGLE = 90
SERVO_HOLD_SECONDS = 2.5
SERVO_POINTER_ANGLES = {
    "general": 20,
    "plastic": 60,
    "can": 120,
    "bottle": 160,
    "unknown": 90,
}
SERVO_LABEL_ALIASES = {
    "general": "general",
    "general_waste": "general",
    "trash": "general",
    "garbage": "general",
    "battery": "general",
    "biological": "general",
    "cardboard": "general",
    "clothes": "general",
    "paper": "general",
    "shoes": "general",
    "plastic": "plastic",
    "can": "can",
    "metal": "can",
    "bottle": "bottle",
    "brown_glass": "bottle",
    "green_glass": "bottle",
    "white_glass": "bottle",
    "unknown": "unknown",
    "none": "unknown",
}
