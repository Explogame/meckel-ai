"""Train the bone landmark pose model. Run after conversion.

Smoke:  python3 scripts/train_bone_pose.py --model yolo11n-pose.pt --imgsz 640 --name bone_n_v1
Final:  python3 scripts/train_bone_pose.py --model yolo11m-pose.pt --imgsz 800 --batch 4 --name bone_m_v1
"""
import argparse

from ultralytics import YOLO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="yolo11n-pose.pt")
    ap.add_argument("--data", default="datasets/denpar-pose/data.yaml")
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--device", default="0")
    ap.add_argument("--name", default="bone_n_v1")
    ap.add_argument("--patience", type=int, default=20)
    a = ap.parse_args()
    model = YOLO(a.model)
    res = model.train(
        data=a.data, imgsz=a.imgsz, epochs=a.epochs, batch=a.batch, device=a.device,
        patience=a.patience, project="runs/pose", name=a.name, exist_ok=True,
        workers=0, cache=False, plots=True,
    )
    print("Best weights:", getattr(res, "save_dir", None))


if __name__ == "__main__":
    main()
