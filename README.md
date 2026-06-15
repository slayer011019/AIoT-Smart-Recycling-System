# AIoT Smart Recycling System

사물인터넷개론 팀프로젝트용 Raspberry Pi 4/5 기반 스마트 분리수거 시스템입니다. 사용자가 쓰레기통에 다가오면 초음파 센서가 감지하고, 카메라로 이미지를 캡처한 뒤 YOLO 모델로 쓰레기를 `plastic`, `can`, `paper`, `unknown` 중 하나로 분류합니다. LCD에는 분리배출 안내가 표시되고, Servo는 해당 분리수거함 뚜껑 열림을 실행하거나 mock mode에서 콘솔로 시뮬레이션합니다.

Mac/Windows에서도 GPIO 라이브러리 없이 `MOCK_MODE = True`로 실행할 수 있습니다.

## System Flow

1. Program starts and displays `AIoT Recycling Ready`
2. Ultrasonic sensor measures distance
3. If `distance < 20cm`, user is detected
4. Camera captures an image
5. YOLO or mock detector classifies the item
6. LCD displays detected label and bin instruction
7. Servo opens the matched bin lid or prints simulated action
8. CSV log is saved to `data/detection_log.csv`
9. If idle, DHT temperature/humidity status is displayed
10. Anomaly rules check sensor values in both idle and detection states

## File Structure

```text
config.py                  mode, pin map, thresholds, mappings
sensors.py                 ultrasonic and DHT sensor access
camera.py                  PiCamera2, USB camera, or mock sample image capture
detector.py                Ultralytics YOLO or filename-based mock detector
lcd_display.py             I2C LCD or console display
servo_control.py           servo control or console simulation
logger.py                  CSV logging with anomaly_status column
anomaly.py                 rule-based anomaly detection
main.py                    main runtime loop and demo CLI
dashboard.py               local HTML dashboard generator
hardware_check.py          Raspberry Pi component test utility
test_modules.py            module-by-module mock tests
demo_run.sh                presentation demo script
WIRING.md                  Raspberry Pi wiring guide
docs/                      report and presentation helper documents
sample_images/             mock demo images
```

## Mock Mode

`config.py` 기본값은 mock mode입니다.

```python
MOCK_MODE = True
```

Run tests:

```bash
python3 test_modules.py
```

Run normal loop:

```bash
python3 main.py
```

## Demo Mode

발표용으로 초음파 거리와 상관없이 감지를 강제할 수 있습니다.

```bash
python3 main.py --force-detect --sample-image sample_images/bottle.jpg --once
python3 main.py --force-detect --sample-image sample_images/can.jpg --once
python3 main.py --force-detect --sample-image sample_images/paper.jpg --once
```

감지 횟수와 idle interval도 조정할 수 있습니다.

```bash
python3 main.py --force-detect --max-events 3 --interval 1
```

전체 발표 mock demo:

```bash
bash demo_run.sh
```

## Dashboard

CSV 로그를 읽어서 외부 서버 없이 로컬 HTML 파일을 생성합니다.

```bash
python3 dashboard.py
```

생성 파일:

```text
reports/dashboard.html
```

표시 내용:

- 전체 감지 횟수
- plastic / can / paper / unknown 개수
- 평균 confidence
- 최근 10개 로그
- anomaly 발생 목록
- 클래스별 비율

## Hardware Check

실제 Raspberry Pi에서 `main.py`를 바로 실행하기 전에 부품별로 점검하세요.

```bash
python3 hardware_check.py --pinmap
python3 hardware_check.py --i2c
python3 hardware_check.py --ultrasonic
python3 hardware_check.py --dht
python3 hardware_check.py --lcd
python3 hardware_check.py --servo
```

전체 점검:

```bash
python3 hardware_check.py --all
```

Mac/mock 환경에서는 실제 GPIO 접근 대신 어떤 테스트가 수행될지 콘솔에 출력합니다. 실제 하드웨어 접근은 `config.MOCK_MODE = False`일 때만 수행합니다.

## Real Mode

Raspberry Pi에서 실제 하드웨어를 사용할 때:

```python
MOCK_MODE = False
```

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Enable I2C and camera:

```bash
sudo raspi-config
```

Then run:

```bash
python3 hardware_check.py --all
python3 main.py
```

## Fixed Pin Map

BCM GPIO 번호 기준입니다.

| Device | BCM GPIO | Physical Pin |
| --- | --- | --- |
| Ultrasonic TRIG | GPIO23 | 16 |
| Ultrasonic ECHO | GPIO24 | 18 |
| DHT DATA | GPIO4 | 7 |
| I2C LCD SDA | GPIO2 | 3 |
| I2C LCD SCL | GPIO3 | 5 |
| Servo Signal | GPIO18 | 12 |

Important wiring notes:

- HC-SR04 ECHO is 5V. Use a 1kΩ/2kΩ voltage divider before GPIO24.
- Servo external 5V power is recommended.
- If using external servo power, connect external GND and Raspberry Pi GND together.
- See [WIRING.md](WIRING.md) before wiring.

## Anomaly Detection

`anomaly.py` checks DHT and ultrasonic values:

- `TEMP_SENSOR_ERROR`
- `HUMIDITY_SENSOR_ERROR`
- `SENSOR_ERROR`
- `SANITATION_RISK`
- `HIGH_HUMIDITY_WARNING`
- `DISTANCE_SENSOR_ERROR`
- `NORMAL`

The status is printed during idle/detection and saved in CSV as `anomaly_status`.

## Submission / Presentation Scenario

1. Show `README.md`, `WIRING.md`, and fixed pin map.
2. Run `python3 test_modules.py`.
3. Run `bash demo_run.sh`.
4. Explain console output: detection, camera, YOLO, LCD, servo, log.
5. Open `reports/dashboard.html`.
6. On Raspberry Pi, run hardware checks in this order:

```bash
python3 hardware_check.py --pinmap
python3 hardware_check.py --i2c
python3 hardware_check.py --ultrasonic
python3 hardware_check.py --dht
python3 hardware_check.py --lcd
python3 hardware_check.py --servo
python3 main.py
```
