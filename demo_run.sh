#!/usr/bin/env bash
set -u

echo "[DEMO] AIoT Smart Recycling System mock demo"

required_images=(
  "sample_images/bottle.jpg"
  "sample_images/can.jpg"
  "sample_images/paper.jpg"
)

missing=0
for image in "${required_images[@]}"; do
  if [ ! -f "$image" ]; then
    echo "[ERROR] Missing $image"
    missing=1
  fi
done

if [ "$missing" -ne 0 ]; then
  echo "[HELP] Create these files before the demo:"
  echo "       sample_images/bottle.jpg"
  echo "       sample_images/can.jpg"
  echo "       sample_images/paper.jpg"
  exit 1
fi

python3 main.py --force-detect --sample-image sample_images/bottle.jpg --once
python3 main.py --force-detect --sample-image sample_images/can.jpg --once
python3 main.py --force-detect --sample-image sample_images/paper.jpg --once
python3 dashboard.py

echo "[DEMO] Done. Open reports/dashboard.html in a browser."
