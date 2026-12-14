# Bone pose training plan

1. Smoke: yolo11n-pose @640, batch 8, patience 20 (local GPU or Colab).
2. VERIFY flip: open runs/pose/<name>/train_batch0.jpg — viewer-left/right keypoints must
   swap correctly on flipped images; visibility-0 keypoints must not be drawn as present.
3. Validate: keypoint PCK/OKS per keypoint + site-level RBL MAE (percentage points) vs
   converted GT on val split; choose confidence thresholds from validation, not guesswork.
4. Final: yolo11m-pose @800 (batch 4 or 2 on 4GB; free T4 if local GPU insufficient).
5. Wire model into /api/bone/analyze (source="model", per-keypoint confidence), consolidate
   with YOLOv8n detections, annotated output, dentist review of landmark corrections.
6. Evaluate MVP + publish limitations. Exclusions per brief section 10 remain excluded.
