"""Produce self-contained contract samples (JSON + base64-embedded SVG) for UI/UX. Stdlib only."""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from meckel.bone.measure import tooth_sites

DISCLAIMER = ("Relative radiographic bone loss is an estimate from this single radiograph. "
              "It is not a periodontal diagnosis or stage. Confirm clinically.")


def build(pose: Path, split: str, stem: str):
    sc = json.loads((pose / split / "sidecar" / f"{stem}.json").read_text(encoding="utf-8"))
    img_bytes = (pose / split / "images" / sc["image"]).read_bytes()
    b64 = base64.b64encode(img_bytes).decode()
    w, h = sc["width"], sc["height"]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<image href="data:image/jpeg;base64,{b64}" width="{w}" height="{h}"/>']
    teeth = []
    for t in sc["teeth"]:
        sites = tooth_sites(t)
        x1, y1, x2, y2 = t["bbox_xyxy"]
        svg.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" fill="none" stroke="#FFFFFF" stroke-width="2"/>')
        for s, pre in zip(sites, ("left", "right")):
            c, a, ap = t["keypoints"][f"{pre}_cej"], t["keypoints"][f"{pre}_abc"], t["keypoints"][f"{pre}_apex"]
            col = "#34C759" if s["status"] == "measured" else ("#FFD60A" if s["status"] == "review" else "#8E8E93")
            if c[2] and a[2] and ap[2]:
                svg.append(f'<polyline points="{c[0]},{c[1]} {a[0]},{a[1]} {ap[0]},{ap[1]}" fill="none" stroke="{col}" stroke-width="3"/>')
                if s["rbl_pct"] is not None:
                    svg.append(f'<text x="{a[0]+8}" y="{a[1]}" fill="{col}" font-size="20">{s["side"]}: {s["rbl_pct"]}%</text>')
        teeth.append({"tooth_index": t["tooth_index"], "tooth_number": None,
                      "bbox_xyxy": t["bbox_xyxy"], "root_type": t["root_type"],
                      "keypoints": t["keypoints"], "sites": sites, "flags": t["flags"]})
    svg.append("</svg>")
    return {"schema_version": "0.1", "source": "denpar_gt",
            "image": {"name": sc["image"], "width": w, "height": h},
            "teeth": teeth, "overlay_svg": "\n".join(svg), "disclaimer": DISCLAIMER}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pose", default="datasets/denpar-pose")
    ap.add_argument("--out", default="docs/bone_samples")
    ap.add_argument("--limit", type=int, default=8)
    a = ap.parse_args()
    pose, out = Path(a.pose), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in list(out.glob('*.json')) + list(out.glob('*.svg')):
        old.unlink()
    n = 0
    for split in ("train", "valid", "test"):
        for sc in sorted((pose / split / "sidecar").glob("*.json")):
            if n >= a.limit:
                break
            doc = build(pose, split, sc.stem)
            if not any(s["status"] == "measured" for t in doc["teeth"] for s in t["sites"]):
                continue
            (out / f"{split}_{sc.stem}.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
            (out / f"{split}_{sc.stem}.svg").write_text(doc["overlay_svg"], encoding="utf-8")
            n += 1
    print(f"Wrote {n} self-contained contract samples to {out}")


if __name__ == "__main__":
    main()
