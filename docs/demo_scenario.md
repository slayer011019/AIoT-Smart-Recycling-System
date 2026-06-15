# Demo Scenario

1. Show idle status with temperature and humidity.
2. Explain that a user approaches the smart recycling bin.
3. Ultrasonic sensor detects distance under 20 cm.
4. Camera captures the trash image.
5. YOLO classifies the item as plastic, can, paper, or unknown.
6. LCD displays the detected class and bin instruction.
7. Servo opens the corresponding bin lid, or console simulates it in mock mode.
8. CSV log is saved to `data/detection_log.csv`.
9. Generate and open `reports/dashboard.html` to show summary statistics.

## Presentation Commands

```bash
python3 main.py --force-detect --sample-image sample_images/bottle.jpg --once
python3 main.py --force-detect --sample-image sample_images/can.jpg --once
python3 main.py --force-detect --sample-image sample_images/paper.jpg --once
python3 dashboard.py
```

Or run the full mock demo:

```bash
bash demo_run.sh
```
