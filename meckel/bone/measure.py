"""Geometric RBL engine: orthogonal projection of ABC onto CEJ->Apex axis (brief section 8)."""
from __future__ import annotations

import math

SIDES = ("viewer_left", "viewer_right")


def site_rbl(cej, abc, apex, vis):
    if cej is None or abc is None or apex is None or 0 in vis:
        return {"rbl_pct": None, "status": "unassessable", "reason": "missing_landmark"}
    ax, ay = apex[0] - cej[0], apex[1] - cej[1]
    length = math.hypot(ax, ay)
    if length < 1e-6:
        return {"rbl_pct": None, "status": "unassessable", "reason": "degenerate_axis"}
    ux, uy = ax / length, ay / length
    proj = (abc[0] - cej[0]) * ux + (abc[1] - cej[1]) * uy
    rbl = proj / length * 100.0
    status, reason = "measured", None
    if 1 in vis:
        status, reason = "review", "occluded_landmark"
    if rbl < 0 or rbl > 100:
        status, reason = "review", "out_of_range_projection"
        rbl = max(0.0, min(100.0, rbl))
    return {"rbl_pct": round(rbl, 1), "status": status, "reason": reason}


def tooth_sites(tooth):
    kp = tooth["keypoints"]
    out = []
    for side, pre in zip(SIDES, ("left", "right")):
        cej, abc, apex = kp[f"{pre}_cej"], kp[f"{pre}_abc"], kp[f"{pre}_apex"]
        vis = (cej[2], abc[2], apex[2])
        res = site_rbl(cej[:2], abc[:2], apex[:2], vis)
        out.append({"side": side, "anatomical": None, **res})
    return out
