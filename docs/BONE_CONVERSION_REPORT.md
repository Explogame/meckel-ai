# DenPAR -> YOLO-Pose conversion report

- apex_border_cut: 29
- gaps_unmatched: 589
- images_test: 200
- images_train: 650
- images_valid: 150
- missing_left_abc: 1589
- missing_left_apex: 1039
- missing_left_cej: 936
- missing_right_abc: 1589
- missing_right_apex: 1039
- missing_right_cej: 918
- teeth: 4402

## Association rules
- CEJ/apex assigned by point-in-bbox (2% margin); left/right by x.
- Single CEJ -> nearer side; single apex duplicated to both sites (one anatomical apex).
- Crest lines matched to gaps between tooth CENTERS (bboxes overlap in x); nearest-gap fallback.
- min-x line endpoint -> left tooth viewer-right site; max-x -> right tooth viewer-left site.
- Outer sites and unmatched gaps -> visibility 0 (unassessable). Border-cut apex -> 0.
- gaps_unmatched counts gaps with no crest line: source annotated only clearly identifiable crests.
