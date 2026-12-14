# Bone-loss output contract v0.1 (FROZEN for UI/UX — 2026-12-14)

Source of truth for the bone module UI. Samples: docs/bone_samples/*.json (+ self-contained .svg).

## JSON shape
{
  "schema_version": "0.1",
  "source": "denpar_gt" | "model",
  "image": {"name", width, height},
  "teeth": [{
    "tooth_index": int,                 // position in image, left->right
    "tooth_number": null | "36",        // clinician-confirmed (decision B); null until assigned
    "bbox_xyxy": [x1,y1,x2,y2],
    "root_type": "single"|"double"|"triple"|"unknown",
    "keypoints": { left_cej|left_abc|left_apex|right_cej|right_abc|right_apex: [x,y,visibility] },
    "sites": [
      {"side":"viewer_left","anatomical":null|"mesial"|"distal",
       "rbl_pct": float|null, "status":"measured"|"review"|"unassessable", "reason": string|null},
      {"side":"viewer_right", ...}
    ],
    "flags": ["apex_duplicated_single_root","three_root_partial_representation","apex_border_cut",...]
  }],
  "overlay_svg": string,                // self-contained annotated radiograph
  "disclaimer": string
}

## UI states (mandatory)
- measured: green site line + RBL% label.
- review: amber; show reason; require clinician confirm before any downstream use.
- unassessable: grey; NO percentage shown; explain missing landmark.
- no teeth detected: empty-state card, never "healthy".
- orientation unknown: keep viewer-left/right labels; never guess mesial/distal.
- tooth_number: dropdown in Correct flow (clinician-confirmed); pre-fill hint only from metadata.

## Rules
- RBL% is scale-invariant (pixel ratio); no mm calibration required.
- Orthogonal projection onto CEJ->Apex axis (not Euclidean).
- Duplicated apex = one anatomical apex, two sites.
- Disclaimer verbatim: "Relative radiographic bone loss is an estimate from this single
  radiograph. It is not a periodontal diagnosis or stage. Confirm clinically."
