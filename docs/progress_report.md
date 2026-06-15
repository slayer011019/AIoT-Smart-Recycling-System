# Progress Report

## 1. Project Goal

Build an AIoT Smart Recycling System that detects a user, captures trash images, classifies the item with YOLO, displays disposal guidance, controls a servo bin lid, and stores CSV logs.

## 2. Requirements

- Raspberry Pi 4/5 support
- Ultrasonic user detection
- Camera image capture
- YOLO-based trash classification
- I2C LCD guidance
- DHT temperature/humidity idle monitoring
- Servo bin lid action
- CSV logging
- Mock mode for Mac/Windows testing
- Dashboard and anomaly detection for presentation

## 3. System Architecture

The system is separated into modules: sensors, camera, detector, display, servo, logger, anomaly detection, dashboard, and main loop. `config.py` controls runtime mode, pin map, thresholds, and label mappings.

## 4. Implementation Progress

- Mock mode implemented and tested
- Real hardware paths implemented with safe fallback
- Demo CLI options added to `main.py`
- Rule-based anomaly detection added
- CSV logging extended with anomaly status
- Local HTML dashboard added
- Hardware check script added
- Wiring guide and demo documents added

## 5. Demo Result

Demo commands classify `bottle.jpg`, `can.jpg`, and `paper.jpg` in mock mode, save results to `data/detection_log.csv`, and generate `reports/dashboard.html`.

## 6. Limitations

- Default YOLO model may not classify all trash categories accurately without a custom trained model.
- Mock sample images are filename-based placeholders.
- Real hardware timing may need adjustment depending on sensor modules and wiring quality.

## 7. Future Work

- Train a custom trash dataset model
- Add more classes such as glass and food waste
- Add cloud upload or database storage
- Add a web server dashboard for live monitoring
- Add buzzer or LED status indicators
