# KRISHI DOCTOR (`NEXTAAPX`) — Wave 3 AI Insect Pest Classifier Report

**Date:** `2026-12-28`  
**Model Version:** `wave3-pests-effv2s-int8-7c`  
**Artifact:** `model/wave3_pests_int8.onnx` (`20.06 MB` INT8 dynamic quantized ONNX, no PyTorch overhead!)  
**Combined Dual-Model RSS (with `v3.0` 50c Disease ONNX):** **`158.1 MB`** (`+31.1 MB` incremental RAM — fits comfortably inside Render Free `512 MB` RAM!)

## 1. Datasets & Cross-Dataset Deduplication (`100% CC BY 4.0`, Raw Only)

| Dataset | Mendeley ID | License | Raw Images Used | Notes |
| --- | --- | --- | --- | --- |
| **Eight Common Tomato Pests** | `s62zm6djd2` (v1) | **`CC BY 4.0`** | `609` | RAW `.7z` archive only (enhanced `.7z` skipped); aggregates IPMImages/NBAIR/web raw images |
| **Tomato Insect Pests (Raw & Aug)** | `ysk546n9np` (v2) | **`CC BY 4.0`** | `1,398` | RAW folder only (`tomato_agu(1000)` strictly excluded!) |

- **Cross-Dataset MD5 Deduplication:** **`543` duplicate images removed** (`2,007 → 1,464` unique, `train=1,170`, `val=294`, stratified 80/20 `seed=42`). Zero train/val leakage.
- **Honest Scope:** Covers **7 insect pest classes via image classification**. `10` remaining pests in `PestCatalog` (`fall_armyworm`, `stem_borers`, `leaf_miners`, `mealybugs`, `cutworms`, `grasshoppers`, `locusts`, `beetles`, `scale_insects`, `leafhoppers`) and **YOLO bounding-box object detection** remain honestly **`coming_soon`**.

## 2. Measured Evaluation (`EfficientNetV2-S`, 20 epochs, `18m 51s` on RTX 3050)

- **FP32 Overall:** **`94.90%` Top-1** (`279/294`), **`93.41%` Macro F1**, **`ECE=0.0205`** (`T=0.8616`)
- **INT8 ONNX Overall:** **`93.54%` Top-1** (`275/294`), **`78.7 ms/img` CPU**, **`20.06 MB`**

| Pest Key | Support | Precision | Recall | F1 (FP32) |
| --- | --- | --- | --- | --- |
| **`fruit_flies`** | 59 | `100.0%` | `100.0%` | **`100.0%`** |
| **`whiteflies`** | 60 | `98.3%` | `98.3%` | **`98.3%`** |
| **`spider_mites`** | 38 | `100.0%` | `94.7%` | **`97.3%`** |
| **`thrips`** | 29 | `87.9%` | `100.0%` | **`93.5%`** |
| **`aphids`** | 52 | `94.1%` | `92.3%` | **`93.2%`** |
| **`bollworms`** | 36 | `91.2%` | `86.1%` | **`88.6%`** |
| **`caterpillars`** | 20 | `81.0%` | `85.0%` | **`82.9%`** |
