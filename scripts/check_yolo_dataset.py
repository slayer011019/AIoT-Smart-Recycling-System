"""Validate the local YOLO waste4 dataset structure."""

from pathlib import Path


DATASET_DIR = Path("datasets/waste4")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
CLASS_COUNT = 4


def main() -> None:
    ok = True
    for split in ["train", "val"]:
        image_dir = DATASET_DIR / "images" / split
        label_dir = DATASET_DIR / "labels" / split
        images = sorted(
            path for path in image_dir.iterdir() if path.suffix.lower() in IMAGE_EXTENSIONS
        )
        print(f"[{split}] images={len(images)}")

        missing = []
        invalid = []
        for image_path in images:
            label_path = label_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                missing.append(label_path)
                continue
            for line_no, line in enumerate(label_path.read_text().splitlines(), start=1):
                parts = line.split()
                if len(parts) != 5:
                    invalid.append((label_path, line_no, "expected 5 columns"))
                    continue
                try:
                    class_id = int(parts[0])
                    values = [float(value) for value in parts[1:]]
                except ValueError:
                    invalid.append((label_path, line_no, "non-numeric value"))
                    continue
                if not 0 <= class_id < CLASS_COUNT:
                    invalid.append((label_path, line_no, f"class id {class_id} out of range"))
                if any(value < 0.0 or value > 1.0 for value in values):
                    invalid.append((label_path, line_no, "bbox value outside 0..1"))

        if missing:
            ok = False
            print(f"[{split}] missing labels:")
            for path in missing[:20]:
                print(f"  - {path}")
            if len(missing) > 20:
                print(f"  ... {len(missing) - 20} more")
        if invalid:
            ok = False
            print(f"[{split}] invalid labels:")
            for path, line_no, reason in invalid[:20]:
                print(f"  - {path}:{line_no}: {reason}")
            if len(invalid) > 20:
                print(f"  ... {len(invalid) - 20} more")

    if ok:
        print("[OK] Dataset structure looks valid.")
    else:
        raise SystemExit("[FAIL] Fix dataset issues before training.")


if __name__ == "__main__":
    main()
