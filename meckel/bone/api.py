"""Bone-loss API v0 (GT-driven for UI integration; model training follows)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

ROOT = Path(__file__).resolve().parent.parent.parent
SAMPLES = ROOT / "docs" / "bone_samples"

router = APIRouter(prefix="/api/bone", tags=["bone"])


@router.get("/samples")
def list_samples():
    out = []
    for p in sorted(SAMPLES.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append({
            "id": p.stem,
            "image": d["image"]["name"],
            "teeth": len(d["teeth"]),
            "measured_sites": sum(1 for t in d["teeth"] for s in t["sites"] if s["status"] == "measured"),
        })
    return {"schema_version": "0.1", "source": "denpar_gt", "samples": out}


@router.get("/samples/{sid}")
def get_sample(sid: str):
    if "/" in sid or ".." in sid:
        raise HTTPException(404, "unknown sample")
    p = SAMPLES / (sid + ".json")
    if not p.is_file():
        raise HTTPException(404, "unknown sample")
    return json.loads(p.read_text(encoding="utf-8"))


@router.post("/analyze")
async def analyze(sample: Optional[str] = Form(None), file: Optional[UploadFile] = File(None)):
    if sample:
        return get_sample(sample)
    raise HTTPException(
        503,
        "Bone landmark model not trained yet. Integrate against /api/bone/samples (source=denpar_gt) for now.",
    )
