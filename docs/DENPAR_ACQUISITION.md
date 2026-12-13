# DenPAR Acquisition & Audit Pre-Read (sourced 2026-12-04)

## Source (verified, open)
- Zenodo record: https://zenodo.org/records/16645076 (DOI 10.5281/zenodo.16645076)
- File: "DenPAR Radiographs Dataset.zip", 141.0 MB, md5 4fcecde6bfa4dc47daec83b1f7856c7f
- Dataset license: CC BY 4.0 (commercial OK with attribution). The journal article is
  CC BY-NC-ND: do NOT reuse paper figures/text in product or marketing.
- Paper: Rasnayaka et al., "DenPAR: Annotated Intra-Oral Periapical Radiographs Dataset
  for Machine Learning", Sci Data 12, 1615 (2025), doi:10.1038/s41597-025-05906-9
- Companion code: https://github.com/chathurawimalasiri/Intraoral-periapical-radiography-codes

## Provenance
1000 IOPA radiographs, Dental Hospital Peradeniya, Sri Lanka (2020-01..2023-01);
ethics ERC/FDS/UOP/2023/45; de-identified; annotated by two MD Restorative Dentistry
specialists (consensus), blind-reviewed by two further specialists.

## Structure (official splits 65/15/20)
Training|Validation|Testing /
  Images (.JPG)
  Masks (Radiograph-wise) (.PNG)
  Masks (Tooth-wise) (per-tooth PNG + COCO)
  Bone Level Annotations (per-image JSON + COCO; crest = POLYLINES)
  Key Points Annotations (JSON: CEJ points both proximal surfaces, apex per root,
                          per-tooth bbox [xmin,ymin,xmax,ymax])
+ metadata spreadsheet: arch, anatomical orientation, FDI per tooth.

## Decision-gate answers (pre-audit)
1. CEJ/apex = points; crest = polylines -> conversion must extract site points with
   anatomical association checks (brief section 5 caution confirmed).
2. FDI present in metadata -> tooth-ID option B stays; metadata = pre-fill hint and
   orientation source for mesial/distal mapping (option C).
3. License CC BY 4.0 -> commercial use permitted with attribution. Cleared.
4. Visibility: only clearly identifiable landmarks annotated -> missing=0; occluded-but-
   established=1 assigned during conversion with specialist rules; never invent.
5. Usable count: 1000 images official splits; auditor will confirm per-split counts.
6. Calibration: none assumed; RBL% is scale-invariant (pixel ratio) so no mm needed.

## Adjacent datasets
- perio-KPT (Zenodo 17272200): RESTRICTED + non-commercial research only -> excluded
  from commercial training; use as protocol/reference only (Banks et al., Comput Biol
  Med 204:111515, 2026).
- PRAD-10K (MICCAI 2025, arXiv:2504.07760): supplementary lead; verify license/access
  before any use.

## Acquisition commands (run yourself)
mkdir -p ~/datasets && cd ~/datasets
wget -O DenPAR.zip "https://zenodo.org/records/16645076/files/DenPAR%20Radiographs%20Dataset.zip?download=1"
md5sum DenPAR.zip   # expect 4fcecde6bfa4dc47daec83b1f7856c7f
unzip DenPAR.zip -d denpar
