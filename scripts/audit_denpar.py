"""DenPAR audit (brief priorities 1-2). Stdlib only. Usage:
   python3 scripts/audit_denpar.py --dataset <dir-or-zip> [--out docs/BONE_DATASET_AUDIT.md]
Probes structure/counts/annotation schema/tooth-ID presence/license. Never modifies the dataset."""
import argparse, json, re, zipfile, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def entries(src: Path):
    if src.suffix == ".zip":
        with zipfile.ZipFile(src) as z:
            for n in z.namelist():
                if not n.endswith("/"):
                    yield n, lambda n=n: z.read(n)
    else:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                yield str(p.relative_to(src)).replace("\\", "/"), lambda p=p: p.read_bytes()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", default="docs/BONE_DATASET_AUDIT.md")
    a = ap.parse_args()
    src = Path(a.dataset)
    counts = collections.Counter()
    label_shapes = collections.Counter()
    coco_keys = set()
    categories = []
    fdi_hits = set()
    license_text = []
    samples = []
    n = 0
    for name, read in entries(src):
        n += 1
        low = name.lower()
        parts = low.split("/")
        split = next((s for s in ("train", "valid", "val", "test") if s in parts), "root")
        if re.search(r"\.(jpg|jpeg|png|bmp|tif)$", low):
            counts[f"images:{split}"] += 1
        elif low.endswith(".txt") and "label" in low:
            counts[f"labels:{split}"] += 1
            try:
                lines = [l for l in read().decode("utf-8", "ignore").splitlines() if l.strip()]
                if not lines:
                    counts[f"empty_labels:{split}"] += 1
                for l in lines[:3]:
                    t = len(l.split())
                    label_shapes["det(5)" if t == 5 else ("pose(5+3k)" if t > 5 and (t - 5) % 3 == 0 else f"other({t})")] += 1
                if len(samples) < 5:
                    samples.append((name, lines[:2]))
            except Exception:
                pass
        elif "mask" in low and low.endswith(".png"):
            counts[f"masks:{split}"] += 1
        elif low.endswith(".json"):
            try:
                d = json.loads(read().decode("utf-8", "ignore"))
                if isinstance(d, dict):
                    coco_keys.update(d.keys())
                    for c in d.get("categories", []):
                        categories.append(str(c.get("name", c.get("id"))))
                    for ann in d.get("annotations", [])[:200]:
                        coco_keys.update(ann.keys())
            except Exception:
                pass
        elif low.endswith((".yaml", ".yml")):
            counts["yaml"] += 1
            if len(samples) < 8:
                samples.append((name, read().decode("utf-8", "ignore").splitlines()[:12]))
        if re.search(r"(license|readme|copying)", low):
            try:
                license_text.append((name, read().decode("utf-8", "ignore")[:1500]))
            except Exception:
                pass
        for m in re.finditer(r"\b[1-4][1-8]\b", name):
            fdi_hits.add(m.group(0))
    for c in categories:
        for m in re.finditer(r"\b[1-4][1-8]\b", c):
            fdi_hits.add(m.group(0))

    r = []
    r.append("# DenPAR Dataset Audit (brief priorities 1-2)\n")
    r.append(f"_Source: `{src}` · files scanned: {n}_\n")
    r.append("## Acquisition (fill manually)\n- Official source URL: **TODO**\n- Version/date: **TODO**\n- License terms summary: **TODO (see captured text below)**\n- Citation: **TODO**\n")
    r.append("## Counts\n")
    r += [f"- {k}: {v}" for k, v in sorted(counts.items())] or ["- none detected"]
    r.append("\n## Label line shapes (token counts)\n")
    r += [f"- {k}: {v}" for k, v in label_shapes.items()] or ["- no txt labels found"]
    r.append(f"\n## COCO-style JSON keys seen: {sorted(coco_keys) or 'none'}")
    r.append(f"\n## Category names (first 40): {categories[:40] or 'none'}")
    r.append(f"\n## FDI-like tokens in filenames/categories: {sorted(fdi_hits) or 'none'}")
    r.append("\n## Samples\n")
    for name, lines in samples:
        r.append(f"### {name}\n```\n" + "\n".join(lines) + "\n```\n")
    r.append("## License / README capture\n")
    for name, txt in license_text[:4]:
        r.append(f"### {name}\n```\n{txt}\n```\n")
    r.append("""## Decision gates (answer before conversion work)
1. Are CEJ / apex / crest present as points, polylines, or masks? (brief assumes convertible; verify)
2. Are tooth IDs (FDI) present and trustworthy? -> decides tooth-ID option A vs B.
3. License permits our intended use (commercial startup)? If not: research-only or seek alternative/consented data.
4. Visibility feasibility: can cut-off/occluded landmarks be distinguished (COCO 0/1/2)?
5. Usable image count after quality filter vs brief expectations.
6. Image calibration metadata present? (needed only for absolute mm, not RBL%)
""")
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(r), encoding="utf-8")
    print(f"Wrote {out}; files={n}; counts={dict(counts)}")

if __name__ == "__main__":
    main()
