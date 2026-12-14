"""Render converted labels as SVG overlays for visual inspection (brief priority 5). Stdlib only."""
from __future__ import annotations

import argparse
from pathlib import Path

COLORS = ["#FF3B30", "#FF9500", "#34C759", "#30B0F0", "#AF52DE", "#FFD60A"]


def render(pose: Path, split: str, stem: str) -> str:
    sc = json_load(pose / split / "sidecar" / f"{stem}.json")
    w, h = sc["width"], sc["height"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             f'<image href="../{split}/images/{sc["image"]}" width="{w}" height="{h}"/>']
    for t in sc["teeth"]:
        x1, y1, x2, y2 = t["bbox_xyxy"]
        parts.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" fill="none" stroke="#FFFFFF" stroke-width="2"/>')
        for i, (name, (px, py, v)) in enumerate(t["keypoints"].items()):
            if v == 0:
                continue
            parts.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{COLORS[i]}"/>')
            parts.append(f'<text x="{px+8}" y="{py-8}" fill="{COLORS[i]}" font-size="16">{name}</text>')
        for pre, col in (("left", "#30B0F0"), ("right", "#FF9500")):
            c, a, ap = t["keypoints"][f"{pre}_cej"], t["keypoints"][f"{pre}_abc"], t["keypoints"][f"{pre}_apex"]
            if c[2] and a[2] and ap[2]:
                parts.append(f'<polyline points="{c[0]},{c[1]} {a[0]},{a[1]} {ap[0]},{ap[1]}" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="6 4"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def json_load(p):
    import json
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pose", default="datasets/denpar-pose")
    ap.add_argument("--split", default="train")
    ap.add_argument("--limit", type=int, default=12)
    a = ap.parse_args()
    pose = Path(a.pose)
    out = pose / "inspect"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for sc in sorted((pose / a.split / "sidecar").glob("*.json"))[: a.limit]:
        (out / (sc.stem + ".svg")).write_text(render(pose, a.split, sc.stem), encoding="utf-8")
        n += 1
    print(f"Wrote {n} inspection SVGs to {out}")


if __name__ == "__main__":
    main()
