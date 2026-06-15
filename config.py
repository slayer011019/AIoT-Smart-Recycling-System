"""
Global configuration for the AIoT Smart Recycling System.

Change MOCK_MODE to False on Raspberry Pi after wiring the sensors and
installing the hardware-specific Python libraries.
"""

from pathlib import Path


# ---------------------------------------------------------------------------
# Runtime mode
# ---------------------------------------------------------------------------

# True: runs on Mac/Windows/Linux without GPIO, camera, LCD, or DHT hardware.
# False: tries to use Raspberry Pi GPIO, DHT, LCD, camera, and servo hardware.
MOCK_MODE = True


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
DHT_SENSOR_TYPE = "DHT22"  # "DHT11" or "DHT22"


# ---------------------------------------------------------------------------
# Camera and model settings
# ---------------------------------------------------------------------------

USE_PICAMERA2 = True
USB_CAMERA_INDEX = 0
CAPTURE_DIR = Path("captures")
SAMPLE_IMAGES_DIR = Path("sample_images")
YOLO_MODEL_PATH = "yolov8n.pt"
YOLO_CONFIDENCE_THRESHOLD = 0.25


# ---------------------------------------------------------------------------
# LCD and logging
# ---------------------------------------------------------------------------

LCD_I2C_ADDRESS = 0x27
LCD_COLUMNS = 16
LCD_ROWS = 2
LOG_FILE = Path("data/detection_log.csv")


# ---------------------------------------------------------------------------
# Classification mapping
# ---------------------------------------------------------------------------

INSTRUCTIONS = {
    "plastic": "Put into Plastic Bin",
    "can": "Put into Can/Metal Bin",
    "paper": "Put into Paper Bin",
    "unknown": "Check manually",
}

# Map YOLO class names to the four labels used by this project.
# Adjust this dictionary if you train a custom trash classification model.
CLASS_MAPPING = {
    "bottle": "plastic",
    "plastic bottle": "plastic",
    "cup": "plastic",
    "can": "can",
    "tin can": "can",
    "metal can": "can",
    "book": "paper",
    "newspaper": "paper",
    "paper": "paper",
    "cardboard": "paper",
}


# Servo angles by label. These can be changed to match your bin lid mechanism.
SERVO_ENABLED = True
SERVO_CLOSED_ANGLE = 0
SERVO_OPEN_SECONDS = 1.5
SERVO_ANGLES = {
    "plastic": 45,
    "can": 90,
    "paper": 135,
    "unknown": 0,
}
