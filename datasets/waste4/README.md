# Waste4 YOLO Dataset

Fine-tuning dataset for the AIoT Smart Recycling System.

Classes:

```text
0 general
1 plastic
2 bottle
3 can
```

Directory layout:

```text
datasets/waste4/
  data.yaml
  images/
    train/
    val/
  labels/
    train/
    val/
```

Each image needs a matching YOLO label file with the same base name.

Example:

```text
images/train/can_001.jpg
labels/train/can_001.txt
```

YOLO label format:

```text
class_id x_center y_center width height
```

Coordinates are normalized from 0.0 to 1.0.

For can-focused fine-tuning, add many labeled can images with class id `3`.
Keep some general, plastic, and bottle examples too, otherwise the model can
become biased toward predicting can.
