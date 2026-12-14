# Bone-loss UI/UX handoff (2026-12-14, for design start Dec 15)

## What exists today
- Frozen contract: docs/BONE_CONTRACT.md (schema v0.1).
- Self-contained samples: docs/bone_samples/*.json + *.svg (overlay_svg embeds the radiograph).
- Live endpoints (GT-driven, source="denpar_gt"):
  - GET  /api/bone/samples            -> list of sample ids + counts
  - GET  /api/bone/samples/{id}       -> full contract JSON incl. overlay_svg
  - POST /api/bone/analyze            -> form field `sample=<id>` returns same contract;
                                          file upload returns 503 until the pose model is trained.
- Render overlay by injecting `overlay_svg` into a container (or data-URI <img>).

## Mandatory UI states
| State | Visual | Behaviour |
|---|---|---|
| measured | green site line + RBL% | show value; clinician Confirm/Dismiss/Correct |
| review | amber + reason | require explicit clinician confirmation before downstream use |
| unassessable | grey, NO percentage | explain missing landmark; never imply "healthy" |
| no teeth | empty-state card | never "no disease" |
| orientation unknown | keep viewer-left/right | never guess mesial/distal |

## Tooth identification (decision B)
- Teeth labelled by image position ("Tooth 1 — leftmost").
- `tooth_number` null until clinician assigns via dropdown in Correct flow (FDI 11–48).
- Metadata pre-fill hint only when reliable; never auto-truth.

## Copy (verbatim)
- "Relative radiographic bone loss is an estimate from this single radiograph. It is not a
  periodontal diagnosis or stage. Confirm clinically."
- Unassessable: "Landmark not visible on this radiograph — measurement unavailable."
- Review: "Landmark uncertain — clinician review required before use."

## Honesty labels
- Badge `source: denpar_gt` = ground-truth-driven demo, NOT model output.
- When the pose model lands, `source: "model"` + per-keypoint confidence appear; UI must show them.
- RBL% is scale-invariant; no mm claims anywhere.

## Out of scope for MVP UI
Staging, treatment recommendations, 3D, longitudinal progression, per-root completeness.
