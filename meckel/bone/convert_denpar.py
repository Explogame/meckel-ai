"""DenPAR -> YOLO-Pose (6 keypoints/tooth) conversion. Stdlib only.

Associations (documented, deterministic):
- CEJ/apex points assigned to teeth by point-in-bbox (2% margin); left/right by x.
- Single CEJ -> nearer side, other side v=0. Single apex -> duplicated to both sites.
- 3 apexes -> leftmost/rightmost used; middle root flagged (not independently measured).
- Crest: interproximal Bone_Lines; min-x endpoint -> left tooth's viewer-right site,
  max-x endpoint -> right tooth's viewer-left site. Outer sites v=0.
- Visibility: present=2; missing or border-cut apex=0. No invented landmarks.
Run: python3 -m meckel.bone.convert_denpar --dataset <dir with Training/Validation/Testing> --out datasets/denpar-pose
"""
from __future__ import annotations

import argparse
import collections
import json
import shutil
from pathlib import Path

SPLITS = {"Training": "train", "Validation": "valid", "Testing": "test"}
KPT = ["left_cej", "left_abc", "left_apex", "right_cej", "right_abc", "right_apex"]
# Horizontal flip swaps viewer-left/right triplets (brief section 7).
FLIP_IDX = [3, 4, 5, 0, 1, 2]


def dims_from_bone_coco(bone_dir: Path):
    for p in sorted(bone_dir.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(d, dict) and "images" in d:
            return {im["file_name"]: (im["width"], im["height"]) for im in d["images"]}
    return {}


def inside(pt, box, margin):
    x, y = pt
    x1, y1, x2, y2 = box
    mx, my = margin * (x2 - x1), margin * (y2 - y1)
    return x1 - mx <= x <= x2 + mx and y1 - my <= y <= y2 + my


def assign_side_points(pts, box):
    if not pts:
        return None, None
    pts = sorted(pts, key=lambda p: p[0])
    if len(pts) == 1:
        cx = (box[0] + box[2]) / 2
        return (pts[0], None) if pts[0][0] < cx else (None, pts[0])
    return pts[0], pts[-1]


def convert(dataset: Path, out: Path):
    stats = collections.Counter()
    for src_split, split in SPLITS.items():
        sdir = dataset / src_split
        if not sdir.is_dir():
            continue
        img_dir = sdir / "Images"
        kp_dir = sdir / "Key Points Annotations"
        bone_dir = sdir / "Bone Level Annotations"
        dims = dims_from_bone_coco(bone_dir)
        (out / split / "images").mkdir(parents=True, exist_ok=True)
        (out / split / "labels").mkdir(parents=True, exist_ok=True)
        (out / split / "sidecar").mkdir(parents=True, exist_ok=True)
        for img in sorted(img_dir.iterdir()):
            if img.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            kp_f = kp_dir / (img.stem + ".json")
            bone_f = bone_dir / (img.stem + ".json")
            if not kp_f.is_file():
                stats["images_without_keypoints"] += 1
                continue
            kp = json.loads(kp_f.read_text(encoding="utf-8"))
            w, h = dims.get(img.name, (0, 0))
            if not w or not h:
                stats["images_without_dims"] += 1
                continue
            boxes = sorted(kp.get("bboxes", []), key=lambda b: b[0])
            cejs, apexes = kp.get("CEJ_Points", []), kp.get("Apex_Points", [])
            lines = json.loads(bone_f.read_text(encoding="utf-8")).get("Bone_Lines", []) if bone_f.is_file() else []
            if not bone_f.is_file():
                stats["images_without_bone"] += 1
            # gap -> crest line whose midpoint x lies in the gap
            # Adjacent tooth bboxes OVERLAP in x, so gaps are defined by tooth CENTERS.
            centers = [(b[0] + b[2]) / 2 for b in boxes]
            gaps = [None] * (len(boxes) - 1)
            used = set()
            for i in range(len(boxes) - 1):
                lo, hi = centers[i], centers[i + 1]
                best, bestd = None, 1e9
                for li, ln in enumerate(lines):
                    if not ln or li in used:
                        continue
                    mid = sum(p[0] for p in ln) / len(ln)
                    if lo <= mid <= hi:
                        d = abs(mid - (lo + hi) / 2)
                        if d < bestd:
                            best, bestd = li, d
                if best is not None:
                    gaps[i] = lines[best]
                    used.add(best)
            # Fallback: unmatched lines go to the nearest gap center.
            for li, ln in enumerate(lines):
                if not ln or li in used or not gaps:
                    continue
                mid = sum(p[0] for p in ln) / len(ln)
                gi = min(range(len(gaps)), key=lambda i: abs(mid - (centers[i] + centers[i + 1]) / 2))
                if gaps[gi] is None:
                    gaps[gi] = ln
                    used.add(li)
            stats["gaps_unmatched"] += sum(1 for g in gaps if g is None)
            teeth = []
            label_lines = []
            for i, box in enumerate(boxes):
                margin = 0.02
                t_cej = [p for p in cejs if inside(p, box, margin)]
                t_apex = [p for p in apexes if inside(p, box, margin)]
                cl, cr = assign_side_points(t_cej, box)
                flags = []
                if len(t_apex) == 1:
                    al = ar = t_apex[0]
                    flags.append("apex_duplicated_single_root")
                    root = "single"
                elif len(t_apex) >= 2:
                    al, ar = sorted(t_apex, key=lambda p: p[0])[0], sorted(t_apex, key=lambda p: p[0])[-1]
                    root = "double" if len(t_apex) == 2 else "triple"
                    if len(t_apex) >= 3:
                        flags.append("three_root_partial_representation")
                else:
                    al = ar = None
                    root = "unknown"
                    flags.append("apex_missing")
                abc_l = abc_r = None
                if i > 0 and gaps[i - 1]:
                    abc_l = max(gaps[i - 1], key=lambda p: p[0])
                if i < len(gaps) and gaps[i]:
                    abc_r = min(gaps[i], key=lambda p: p[0])
                kps = {}
                for name, pt in zip(KPT, [cl, abc_l, al, cr, abc_r, ar]):
                    if pt is None:
                        kps[name] = [0.0, 0.0, 0]
                        stats[f"missing_{name}"] += 1
                    else:
                        v = 2
                        if name.endswith("apex") and (pt[1] <= 0.015 * h or pt[1] >= 0.985 * h):
                            v = 0
                            flags.append("apex_border_cut")
                            stats["apex_border_cut"] += 1
                        kps[name] = [round(pt[0], 3), round(pt[1], 3), v]
                x1, y1, x2, y2 = box
                xc, yc = (x1 + x2) / 2 / w, (y1 + y2) / 2 / h
                bw, bh = (x2 - x1) / w, (y2 - y1) / h
                parts = [f"0 {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}"]
                for name in KPT:
                    px, py, v = kps[name]
                    parts.append(f"{px / w:.6f} {py / h:.6f} {v}")
                label_lines.append(" ".join(parts))
                teeth.append({"tooth_index": i + 1, "bbox_xyxy": box, "root_type": root,
                              "keypoints": kps, "flags": sorted(set(flags))})
                stats["teeth"] += 1
            (out / split / "labels" / (img.stem + ".txt")).write_text("\n".join(label_lines) + "\n", encoding="utf-8")
            (out / split / "sidecar" / (img.stem + ".json")).write_text(json.dumps(
                {"image": img.name, "width": w, "height": h, "teeth": teeth}, indent=1), encoding="utf-8")
            shutil.copy2(img, out / split / "images" / img.name)
            stats[f"images_{split}"] += 1
    (out / "data.yaml").write_text(
        f"path: {out.resolve()}\ntrain: train/images\nval: valid/images\ntest: test/images\n"
        "kpt_shape: [6, 3]\nflip_idx: {flip}\nnames:\n  0: tooth\n".replace("{flip}", str(FLIP_IDX)), encoding="utf-8")
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", default="datasets/denpar-pose")
    a = ap.parse_args()
    stats = convert(Path(a.dataset).expanduser(), Path(a.out))
    print("conversion stats:", dict(sorted(stats.items())))
    rep = Path("docs/BONE_CONVERSION_REPORT.md")
    rep.write_text(
        "# DenPAR -> YOLO-Pose conversion report\n\n"
        + "\n".join(f"- {k}: {v}" for k, v in sorted(stats.items()))
        + "\n\n## Association rules\n"
        "- CEJ/apex assigned by point-in-bbox (2% margin); left/right by x.\n"
        "- Single CEJ -> nearer side; single apex duplicated to both sites (one anatomical apex).\n"
        "- Crest lines matched to gaps between tooth CENTERS (bboxes overlap in x); nearest-gap fallback.\n"
        "- min-x line endpoint -> left tooth viewer-right site; max-x -> right tooth viewer-left site.\n"
        "- Outer sites and unmatched gaps -> visibility 0 (unassessable). Border-cut apex -> 0.\n"
        "- gaps_unmatched counts gaps with no crest line: source annotated only clearly identifiable crests.\n",
        encoding="utf-8")
    print(f"Wrote {rep}")


if __name__ == "__main__":
    main()
