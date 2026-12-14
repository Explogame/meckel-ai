from __future__ import annotations

from typing import List, Sequence, Tuple

# The two classes that may never claim the same region of an image.
CONFLICT_CLASSES = {"periapical_lesion", "caries"}


def area(a: Sequence[float]) -> float:
    return max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])


def intersection(a: Sequence[float], b: Sequence[float]) -> float:
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def iou(a: Sequence[float], b: Sequence[float]) -> float:
    inter = intersection(a, b)
    union = area(a) + area(b) - inter
    return inter / union if union > 0 else 0.0


def ios(a: Sequence[float], b: Sequence[float]) -> float:
    """Intersection over the smaller box's area (catches containment)."""
    inter = intersection(a, b)
    smaller = min(area(a), area(b))
    return inter / smaller if smaller > 0 else 0.0


def conflict_pairs(
    boxes_xyxy: Sequence[Sequence[float]],
    class_names: Sequence[str],
    iou_threshold: float = 0.2,
    ios_threshold: float = 0.6,
) -> List[Tuple[int, int]]:
    """Index pairs of different-class boxes claiming the same region."""
    pairs: List[Tuple[int, int]] = []
    n = len(boxes_xyxy)
    for i in range(n):
        if class_names[i] not in CONFLICT_CLASSES:
            continue
        for j in range(i + 1, n):
            if class_names[j] not in CONFLICT_CLASSES or class_names[i] == class_names[j]:
                continue
            a, b = boxes_xyxy[i], boxes_xyxy[j]
            if iou(a, b) >= iou_threshold or ios(a, b) >= ios_threshold:
                pairs.append((i, j))
    return pairs
