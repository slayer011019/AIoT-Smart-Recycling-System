# AIoT Smart Recycling System

Raspberry Pi 5 기반 쓰레기 분리수거 안내 시스템입니다. 초음파 센서가 물체 접근을 감지하면 CSI 카메라가 이미지를 캡처하고, YOLO waste classification 모델로 결과를 추론합니다. 최종 라벨은 평가 기준에 맞춰 `general`, `plastic`, `bottle`, `can` 네 가지로 정규화되며, LCD와 SG90 서보 포인터로 분리수거 방향을 안내합니다.

## Current Status

- Board: Raspberry Pi 5
- Camera: CSI camera (`ov5647`) with Picamera2
- Model: `models/trash-best.pt`
- Runtime mode: `MOCK_MODE = False` on Raspberry Pi
- LCD: I2C 1602, address `0x27`
- Servo: SG90 pointer arrow, not a lid opener
- Camera optimization: Picamera2 is initialized once and reused
- Fast test mode: `--votes 1`
- Stable test mode: `--votes 3`

## System Flow

1. Ultrasonic sensor checks object distance.
2. If `distance < 20cm`, the system captures an image.
3. YOLO detects raw waste classes.
4. Raw labels are mapped to the four evaluation classes.
5. LCD shows the disposal instruction.
6. Servo points to the matching category.
7. Detection result is saved to `data/detection_log.csv`.
8. In idle state, LCD shows DHT temperature and humidity.

## Evaluation Classes

| Final Label | Korean | Raw Model Labels |
| --- | --- | --- |
| `general` | 일반쓰레기 | `trash`, `biological`, `paper`, `cardboard`, `clothes`, `shoes`, `battery` |
| `plastic` | 플라스틱류 | `plastic` |
| `bottle` | 병류 | `brown-glass`, `green-glass`, `white-glass` |
| `can` | 캔/고철류 | `metal` |

Unknown or unmapped detections become `unknown`.

## Model

The project expects the YOLO model at:

```text
models/trash-best.pt
```

This file is intentionally ignored by Git because it is large. Put the model file in `models/` after cloning or deploying.

Current model source:

```text
Hugging Face repo: kendrickfff/waste-classification-yolov8-ken
Model file: yolov8n-waste-12cls-best.pt
```

Model class names:

```text
battery, biological, brown-glass, cardboard, clothes, green-glass,
metal, paper, plastic, shoes, trash, white-glass
```

Check model classes:

```bash
python3 - <<'PY'
from ultralytics import YOLO
model = YOLO("models/trash-best.pt")
print(model.names)
PY
```

## Hardware Pin Map

BCM GPIO numbering is used in code.

| Device | BCM GPIO | Physical Pin | Note |
| --- | --- | --- | --- |
| HC-SR04 TRIG | GPIO23 | 16 | output |
| HC-SR04 ECHO | GPIO24 | 18 | input through voltage divider |
| DHT DATA | GPIO4 | 7 | DHT11 currently used |
| I2C LCD SDA | GPIO2 | 3 | I2C bus 1 |
| I2C LCD SCL | GPIO3 | 5 | I2C bus 1 |
| Servo Signal | GPIO18 | 12 | SG90 pointer |

Important wiring notes:

- HC-SR04 ECHO is a 5V signal. Use a 1k/2k voltage divider before GPIO24.
- Servo VCC should use external 5V power.
- External servo power GND must be connected to Raspberry Pi GND.
- BCM GPIO18 is physical pin 12, not physical pin 18.
- LCD address is `0x27`; if text disappears, adjust the blue contrast potentiometer first.

## Servo Pointer Angles

The SG90 servo points a physical arrow toward the detected category.

| Label | Angle |
| --- | --- |
| `general` | 20° |
| `plastic` | 60° |
| `unknown` / home | 90° |
| `can` | 120° |
| `bottle` | 160° |

Suggested display boundaries:

```text
0-40      general
40-90     plastic
90-140    can
140-180   bottle
```

If the mounted arrow direction is reversed or offset, adjust `SERVO_POINTER_ANGLES` in `config.py`.

## LCD Output

The LCD uses short ASCII messages for reliable 1602 display output:

| Label | LCD Line 1 | LCD Line 2 |
| --- | --- | --- |
| `general` | `GENERAL WASTE` | `EMPTY CONTENTS` |
| `plastic` | `PLASTIC` | `EMPTY DRINK` |
| `bottle` | `BOTTLE` | `EMPTY CONTENTS` |
| `can` | `CAN / METAL` | `EMPTY CAN` |
| `unknown` | `UNKNOWN` | `TRY AGAIN` |

Korean instructions are still saved in CSV logs through `config.INSTRUCTIONS`.

## Raspberry Pi Setup

```bash
cd ~/trash
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
pip install -r requirements.txt
```

Install useful system packages:

```bash
sudo apt update
sudo apt install -y i2c-tools python3-picamera2 python3-opencv python3-lgpio python3-gpiozero
sudo raspi-config nonint do_i2c 0
```

If group permissions were changed, log out and reconnect.

## Hardware Checks

Run component checks before running `main.py`.

```bash
cd ~/trash
source .venv/bin/activate

python3 hardware_check.py --pinmap
python3 hardware_check.py --ultrasonic
python3 hardware_check.py --servo
python3 hardware_check.py --dht
python3 hardware_check.py --i2c
python3 hardware_check.py --lcd
```

I2C LCD should show `0x27`:

```bash
i2cdetect -y 1
```

## Running The System

Fast forced test without waiting for ultrasonic trigger:

```bash
python3 main.py --force-detect --once --votes 1
```

More stable forced test with majority voting:

```bash
python3 main.py --force-detect --once --votes 3
```

Real presentation loop using ultrasonic trigger:

```bash
python3 main.py --votes 1
```

Continuous forced rehearsal:

```bash
python3 main.py --force-detect --votes 1
```

Stop with `Ctrl+C`.

## Performance Notes

Current fast settings in `config.py`:

```python
CAMERA_STILL_SIZE = (1280, 720)
CAMERA_WARMUP_SECONDS = 0.5
YOLO_IMAGE_SIZE = 320
```

Picamera2 is initialized once at startup and reused for later captures. This avoids reopening the camera for every detection event.

Observed inference speed on Raspberry Pi 5:

```text
YOLO inference: about 1.1 seconds per frame
```

For higher accuracy, increase `YOLO_IMAGE_SIZE` to `416` or `640`. For faster response, keep `320` or lower it to `256`.

## Dataset Fine-Tuning

For can-focused fine-tuning, use the dataset skeleton:

```text
datasets/waste4/
  data.yaml
  images/train/
  images/val/
  labels/train/
  labels/val/
```

Class IDs:

```text
0 general
1 plastic
2 bottle
3 can
```

Validate dataset labels:

```bash
python3 scripts/check_yolo_dataset.py
```

Fine-tune from the current model:

```bash
python3 scripts/train_waste4_finetune.py
```

Best weights will be written to:

```text
runs/train/waste4_can_finetune/weights/best.pt
```

After validating the new model:

```bash
cp runs/train/waste4_can_finetune/weights/best.pt models/trash-best.pt
```

## Deployment To Raspberry Pi

Mac to Pi:

```bash
rsync -av --delete \
  --exclude '.git' \
  --exclude '__pycache__' \
  --exclude '**/__pycache__' \
  --exclude '.venv' \
  --exclude 'venv' \
  --exclude '.DS_Store' \
  --exclude 'captures' \
  --exclude 'data/detection_log.csv' \
  /Users/lee/iot/trash/ aiot@192.168.0.56:~/trash/
```

If SSH needs the known-hosts workaround:

```bash
ssh -o IPQoS=none \
  -o StrictHostKeyChecking=accept-new \
  -o UserKnownHostsFile=/tmp/trash_known_hosts \
  aiot@192.168.0.56
```

## Logs

Detection logs are saved to:

```text
data/detection_log.csv
```

Fields:

```text
timestamp,distance,label,confidence,temperature,humidity,instruction,anomaly_status
```

Recent can logs:

```bash
grep -i ",can," data/detection_log.csv | tail
```

## Mock Mode

For Mac or no-hardware demos:

```python
MOCK_MODE = True
```

Run module tests:

```bash
python3 test_modules.py
```

Run sample image demos:

```bash
python3 main.py --force-detect --sample-image sample_images/bottle.jpg --once
python3 main.py --force-detect --sample-image sample_images/can.jpg --once
python3 main.py --force-detect --sample-image sample_images/paper.jpg --once
```
