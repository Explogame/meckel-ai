from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import numpy as np
from PIL import Image
from ultralytics import YOLO

TARGET_CLASSES = ["periapical_lesion", "caries"]

CLASS_SHORT = {
    "periapical_lesion": "PAL",
    "caries": "CAR",
}

DEFAULT_THRESHOLDS = {
    "periapical_lesion": 0.50,
    "caries": 0.50,
}


@dataclass
class Detection:
    detection_id: int
    class_name: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int


from meckel.io.overlap import conflict_pairs


def load_model(weights_path: str | Path) -> YOLO:
    path = Path(weights_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Model weights not found at: {path}. "
            "Copy best.pt from your training run into weights/ first."
        )
    return YOLO(str(path))


def _suppress_cross_class_conflicts(detections):
    """A region cannot be both caries and periapical; keep higher confidence."""
    if len(detections) < 2:
        return detections
    xyxy = [(d.x1, d.y1, d.x2, d.y2) for d in detections]
    classes = [d.class_name for d in detections]
    removed = set()
    for i, j in conflict_pairs(xyxy, classes, 0.2, 0.6):
        if i in removed or j in removed:
            continue
        removed.add(j if detections[i].confidence >= detections[j].confidence else i)
    return [d for k, d in enumerate(detections) if k not in removed]


def run_detection(
    model: YOLO,
    image: Image.Image,
    thresholds: Dict[str, float],
) -> List[Detection]:
    """
    Run inference and return detections for all target classes,
    filtered by per-class confidence thresholds, sorted by confidence.
    """
    device = os.environ.get("MECKEL_DEVICE", "cpu")
    min_conf = min(thresholds.values()) if thresholds else 0.05

    results = model.predict(
        source=np.asarray(image.convert("RGB")),
        conf=min_conf,
        device=device,
        verbose=False,
    )

    names = model.names
    detections: List[Detection] = []

    for result in results:
        boxes = result.boxes
        if boxes is None:
            continue

        xyxy = boxes.xyxy.cpu().numpy()
        confs = boxes.conf.cpu().numpy()
        classes = boxes.cls.cpu().numpy()

        for xy, cf, cl in zip(xyxy, confs, classes):
            class_name = names.get(int(cl), str(int(cl)))
            if class_name not in TARGET_CLASSES:
                continue
            threshold = thresholds.get(class_name, 0.30)
            if float(cf) < threshold:
                continue

            detections.append(
                Detection(
                    detection_id=0,
                    class_name=class_name,
                    confidence=float(cf),
                    x1=int(round(xy[0])),
                    y1=int(round(xy[1])),
                    x2=int(round(xy[2])),
                    y2=int(round(xy[3])),
                )
            )

    detections.sort(key=lambda d: d.confidence, reverse=True)
    detections = _suppress_cross_class_conflicts(detections)
    for idx, det in enumerate(detections, start=1):
        det.detection_id = idx

    return detections