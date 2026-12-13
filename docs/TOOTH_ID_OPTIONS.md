# Tooth identification — decision record (pending CTO sign-off)

Goal: associate each finding with an FDI tooth number (quadrant 1-4 + position 1-8, e.g. 36).

Constraint: isolated periapical radiographs lack reliable quadrant context; the pose model
outputs boxes + keypoints, not names. Numbering is a separate classification problem.

- Option A: auto-numbering classifier trained on DenPAR FDI labels (only if audit proves IDs
  exist and are trustworthy). Risk: wrong number = wrong chart tooth. Defer.
- Option B (RECOMMENDED for MVP): teeth labeled by image position ("Tooth 1 - leftmost"...);
  dentist assigns/confirms FDI in the existing Correct flow via a tooth-number dropdown.
  Zero ML risk; number becomes clinician-confirmed metadata; feeds later mesial/distal mapping.
- Option C: pre-fill B's dropdown from acquisition metadata / orientation markers when present;
  never treated as truth.

Decision: ____ (CTO). Default proceeding assumption: B + C-as-hint.
