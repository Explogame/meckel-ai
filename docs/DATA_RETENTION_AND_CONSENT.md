# Data Retention & Consent (NDPA-2023 aligned, v1)

## What we store today
- Review log (JSONL): image filename/reference, thresholds, per-finding class, box,
  status, clinician notes. **No pixel data is persisted by the API.**
- Curation overlay (JSONL): curator decisions on public dataset images.
- Uploaded images: processed in memory for inference; not written to disk by the app.

## Commitments
1. Consent capture at upload for any real patient image (checkbox + notice text from
   docs/DISCLAIMERS.md); demo/sample mode exempt (bundled public images).
2. Retention: review metadata retained for model-improvement audit; deletion on
   request via documented endpoint/process (to be implemented in P1).
3. De-identification: filenames must not contain patient identifiers; UI warns on upload.
4. Access: clinician token gate (MECKEL_ACCESS_TOKEN) on patient-data endpoints;
   curation tool behind named-account basic auth.
5. No sale of patient-derived data. Public-dataset-derived artifacts carry CC BY 4.0
   attribution (DenPAR, dental-xray-dataset).
6. Breach/incident: log via request-id trail; owner = CTO; notify per NDPA timelines.

Open items (P1): deletion endpoint, consent UI, DPIA review by counsel, retention timer.
