"""DenPAR-aware dataset audit (brief priorities 1-2). Stdlib only.

Usage: python3 scripts/audit_denpar.py --dataset <dir-or-zip> [--out docs/BONE_DATASET_AUDIT.md]
Read-only. Refuses to report on an empty dataset.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPLIT_ALIASES = {"train": "train", "training": "train", "valid": "valid",
                 "val": "valid", "validation": "valid", "test": "test", "testing": "test"}
IMG_RE = re.compile(r"\.(jpe?g|png|bmp|tiff?)$", re.I)
SPREAD_RE = re.compile(r"\.(xlsx|xls|csv|ods)$", re.I)
FDI_RE = re.compile(r"\b[1-4][1-8]\b")
MAX_JSON_BYTES = 2_000_000


def entries(src: Path):
    if src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src) as z:
            for info in z.infolist():
                if not info.is_dir():
                    yield info.filename.replace("\\", "/"), (lambda i=info: z.read(i)), info.file_size
    else:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                yield str(p.relative_to(src)).replace("\\", "/"), p.read_bytes, p.stat().st_size


def split_of(parts):
    for part in parts:
        hit = SPLIT_ALIASES.get(part.lower())
        if hit:
            return hit
    return "root"


def walk_keys(obj, prefix="", depth=0, out=None, names=None, flags=None):
    if out is None:
        out, names, flags = set(), set(), set()
    if depth > 4:
        return out, names, flags
    if isinstance(obj, dict):
        for k, v in list(obj.items())[:40]:
            path = f"{prefix}.{k}" if prefix else str(k)
            out.add(path)
            low = str(k).lower()
            if "categor" in low or "label" in low or "name" in low:
                if isinstance(v, str):
                    names.add(v)
                elif isinstance(v, list):
                    for it in v[:60]:
                        if isinstance(it, dict):
                            nm = it.get("name") or it.get("label")
                            if nm:
                                names.add(str(nm))
            if "visib" in low:
                flags.add(path)
            walk_keys(v, path, depth + 1, out, names, flags)
    elif isinstance(obj, list) and obj:
        walk_keys(obj[0], prefix + "[]", depth + 1, out, names, flags)
    return out, names, flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", default="docs/BONE_DATASET_AUDIT.md")
    a = ap.parse_args()
    src = Path(a.dataset).expanduser()
    if not src.exists():
        raise SystemExit(f"REFUSING: path does not exist: {src}")

    counts = collections.Counter()
    label_shapes = collections.Counter()
    json_keypaths = set()
    categories = set()
    visibility_keys = set()
    fdi = set()
    spreadsheets = []
    license_text = []
    json_samples = {}
    yaml_samples = []
    parse_fail = []
    total = 0

    for name, read, size in entries(src):
        total += 1
        parts = name.split("/")
        low = name.lower()
        parent = parts[-2] if len(parts) > 1 else "(root)"
        split = split_of(parts[:-1])
        fdi.update(FDI_RE.findall(name))

        if IMG_RE.search(low):
            kind = "masks" if "mask" in low else "images"
            counts[f"{kind}:{split}"] += 1
            continue
        if SPREAD_RE.search(low):
            spreadsheets.append(f"{name} ({size} bytes)")
            continue
        if low.endswith(".txt"):
            if "label" in low:
                counts[f"labels_txt:{split}"] += 1
                try:
                    lines = [l for l in read().decode("utf-8", "ignore").splitlines() if l.strip()]
                except Exception:
                    continue
                if not lines:
                    counts[f"empty_labels:{split}"] += 1
                for l in lines[:3]:
                    t = len(l.split())
                    label_shapes["det(5)" if t == 5 else ("pose(5+3k)" if t > 5 and (t - 5) % 3 == 0 else f"other({t})")] += 1
            elif re.search(r"(license|readme|copying)", low):
                license_text.append((name, read().decode("utf-8", "ignore")[:1500]))
            continue
        if low.endswith(".json"):
            counts[f"json:{split}:{parent}"] += 1
            if size > MAX_JSON_BYTES:
                parse_fail.append(f"{name} ({size} bytes - skipped, too large)")
                continue
            try:
                raw = read().decode("utf-8", "ignore")
                data = json.loads(raw)
            except Exception as exc:
                parse_fail.append(f"{name} ({type(exc).__name__})")
                continue
            kp, nm, vis = walk_keys(data)
            json_keypaths.update(kp)
            categories.update(nm)
            visibility_keys.update(vis)
            fdi.update(FDI_RE.findall(raw[:20000]))
            if re.search(r"(key\s*point|keypoint|bone|crest)", parent, re.I):
                bucket = json_samples.setdefault(parent, [])
                if len(bucket) < 2:
                    bucket.append((name, raw[:2000]))
            continue
        if low.endswith((".yaml", ".yml")):
            counts["yaml"] += 1
            if len(yaml_samples) < 4:
                yaml_samples.append((name, read().decode("utf-8", "ignore")[:1200]))
            continue
        if re.search(r"(license|readme|copying)", low):
            try:
                license_text.append((name, read().decode("utf-8", "ignore")[:1500]))
            except Exception:
                pass

    if not any(k.startswith("images:") for k in counts):
        raise SystemExit("REFUSING: no images found under --dataset; check the path/extraction before auditing.")

    r = ["# DenPAR Dataset Audit (brief priorities 1-2)\n",
         f"_Source: `{src}` · files scanned: {total}_\n",
         "## Acquisition\nSee docs/DENPAR_ACQUISITION.md (Zenodo 16645076, CC BY 4.0, md5 4fcecde6bfa4dc47daec83b1f7856c7f). Verified complete 2026-12-14.\n",
         "## Counts (by split / directory)\n"]
    r += [f"- {k}: {v}" for k, v in sorted(counts.items())]
    r.append("\n## Label line shapes (txt, if any)\n")
    r += [f"- {k}: {v}" for k, v in label_shapes.items()] or ["- no txt labels found (DenPAR annotates in JSON)"]
    r.append("\n## JSON key paths observed\n")
    r += [f"- `{k}`" for k in sorted(json_keypaths)[:150]] or ["- none"]
    r.append(f"\n## Visibility-like keys: {sorted(visibility_keys) or 'none found'}")
    r.append(f"\n## Category / label names (first 60): {sorted(categories)[:60] or 'none'}")
    r.append(f"\n## FDI-like tokens seen: {sorted(fdi) or 'none'}")
    r.append(f"\n## Metadata spreadsheets: {spreadsheets or 'none found'}")
    r.append(f"\n## JSON parse failures / skips: {parse_fail[:20] or 'none'}")
    r.append("\n## Sample annotation JSON (truncated)\n")
    if json_samples:
        for parent, items in json_samples.items():
            for name, raw in items:
                r.append(f"### {parent} — {name}\n```json\n{raw}\n```\n")
    else:
        r.append("- no keypoint/bone-level JSON samples captured\n")
    if yaml_samples:
        r.append("## YAML samples\n")
        for name, raw in yaml_samples:
            r.append(f"### {name}\n```yaml\n{raw}\n```\n")
    if license_text:
        r.append("## License / README capture\n")
        for name, raw in license_text[:4]:
            r.append(f"### {name}\n```\n{raw}\n```\n")
    r.append("""## Decision gates (answer before conversion)
1. CEJ / apex JSON schema: exact field names, per-tooth grouping, bbox format.
2. Crest representation: polyline point lists? per-image or per-tooth? site association rules.
3. FDI + orientation metadata usable as pre-fill hint (tooth-ID decision B stays clinician-confirmed).
4. Visibility: does the source encode it, or must conversion assign 0/1/2 by our rules?
5. Usable counts per official split after quality filtering.
6. Multi-rooted apex association: how are per-root apexes identified?
""")
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(r), encoding="utf-8")
    print(f"Wrote {out}; files={total}")
    print("counts:", dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
