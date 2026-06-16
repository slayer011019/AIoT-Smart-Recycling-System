"""Fine-tune the current trash YOLO model on the waste4 dataset."""

from pathlib import Path

from ultralytics import YOLO


BASE_MODEL = Path("models/trash-best.pt")
DATA_YAML = Path("datasets/waste4/data.yaml")
PROJECT = Path("runs/train")
RUN_NAME = "waste4_can_finetune"


def main() -> None:
    if not BASE_MODEL.exists():
        raise FileNotFoundError(f"Base model not found: {BASE_MODEL}")
    if not DATA_YAML.exists():
        raise FileNotFoundError(f"Dataset YAML not found: {DATA_YAML}")

    model = YOLO(str(BASE_MODEL))
    results = model.train(
        data=str(DATA_YAML),
        epochs=60,
        imgsz=640,
        batch=8,
        project=str(PROJECT),
        name=RUN_NAME,
        patience=15,
        device="cpu",
    )

    best = PROJECT / RUN_NAME / "weights" / "best.pt"
    print("training results:", results)
    print("best weights:", best)
    print("copy this to models/trash-best.pt after validating it")


if __name__ == "__main__":
    main()
