# KRISHI DOCTOR — Reproducible ML Training Pipeline (`ml_pipeline/`)

Train **Wave 1 (`EfficientNetV2-S` / `MobileNetV3` / `ConvNeXt-Tiny`)** on a **GPU environment** (Kaggle Notebooks, Google Colab T4/A100, RunPod, etc.). **Never run training inside Vercel or Render Free.**

## Official Datasets (Verify Licenses First)
- **PlantVillage (CC0 1.0):** `https://github.com/spMohanty/PlantVillage-Dataset`
- **PlantDoc (CC BY 4.0 — Real-world field images):** `https://github.com/pratikkayal/PlantDoc-Dataset`
- **CGIAR Open Datasets (typically CC BY 4.0):** `https://www.cgiar.org/`

## Reproducible 10-Step Workflow
1. Place raw downloaded datasets under `raw_datasets/<dataset_key>/<class_name>/*.jpg`.
2. **Verify & Deduplicate (SHA-256 + perceptual hash):**
   ```bash
   python ml_pipeline/01_verify_and_dedupe.py --input raw_datasets --out work/manifest_clean.csv
   ```
3. **Leakage-Free Grouped Split (`train` / `val` / `test` + separate `field_test`):**
   ```bash
   python ml_pipeline/02_build_splits.py --manifest work/manifest_clean.csv --field-source plantdoc --out work/splits/
   ```
4. **GPU Transfer-Learning Training:**
   ```bash
   python ml_pipeline/03_train.py --data work/splits --arch efficientnet_v2_s --epochs 25 --batch-size 32 --out work/run_v2/
   ```
5. **Temperature Scaling Calibration + Independent Field Evaluation:**
   ```bash
   python ml_pipeline/04_calibrate_and_evaluate.py --checkpoint work/run_v2/best_model.pth --classes work/run_v2/class_names.json --val-dir work/splits/val --field-dir work/splits/field_test --out work/run_v2/model_card.json
   ```
6. **Export ONNX for Fast Production CPU Inference:**
   ```bash
   python ml_pipeline/05_export_onnx.py --checkpoint work/run_v2/best_model.pth --classes work/run_v2/class_names.json --out work/run_v2/model.onnx
   ```
7. **Register & Promote:** Upload verified artifacts to S3/R2, insert a `model_versions` row (`is_staging=True`), smoke-test against production traffic, and promote to `is_active=True` ONLY if `field_test` Macro F1 beats the current baseline.
