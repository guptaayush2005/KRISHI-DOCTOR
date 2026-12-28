# AI KISAN DOCTOR — AI Model Audit & External Field-Test Plan (`AI-001–004`)

**Date:** `2026-12-28` | **Model Weights Modified:** **NO** | **External Field Accuracy Claimed:** **ONLY where measured (`v3.0` PlantDoc)**

## 1. Live Measured ONNX Runtime Audit (`onnx_audit.py`, CPUExecutionProvider, 2 threads, NO PyTorch!)
- **Base Python RSS:** `49.85 MB`
- **All 3 models loaded simultaneously cumulative RSS:** **`124.3 MB`** (fits Render Free `512 MB` easily)
- **`TORCH_LOADED`:** **`False`**

| Model | File | Size | Classes | Card Match | Input → Output | Single Median / TTA-3 | Val Top-1 / Macro F1 (`n`) | External `field_test` | Card Temp vs Runtime Temp | Promotion Gate |
| --- | --- | ---: | ---: | :---: | --- | --- | --- | --- | --- | --- |
| **`disease_v3`** | `model/v3_effv2s_int8.onnx` | `20.11 MB` | **`50`** (`19` crops) | YES | `image[b,3,224,224]` → `logits[b,50]` | `71.4 ms` / `215.0 ms` | `99.01%` / `99.01%` (`4,134`) | **`68.22%`** (`n=236` PlantDoc) | `0.6763` vs **`1.08`** *(intentional field-safe T)* | **`PASSED`** |
| **`pest_w3`** | `model/wave3_pests_int8.onnx` | `20.06 MB` | **`7`** | YES | `image[b,3,224,224]` → `logits[b,7]` | `83.2 ms` / `263.5 ms` | `94.90%` / `93.41%` (`294`) | **`None` (Pending)** | `0.8616` vs **`0.95`** *(slight softening)* | **`FALSE` (needs field test)** |
| **`nutrient_w4`** | `model/wave4_nutrients_int8.onnx` | `20.06 MB` | **`8`** | YES | `image[b,3,224,224]` → `logits[b,8]` | `94.2 ms` / `285.5 ms` | `84.97%` / `82.33%` (`173`) | **`None` (Pending)** | `1.1223` vs `1.1223` *(exact match)* | **`FALSE` (needs field test)** |

## 2. Verified Key Findings & Honest Limitations
1. **`disease_v3` `val.per_class` gap:** `v3_model_card.json` currently stores only **`15` rows** (legacy Tomato/Potato/Pepper subset) under `val.per_class`, even though all `50` classes are present in `classes` and the `50×50` confusion matrix.
2. **Real-world domain gap (`disease_v3`):** `99.01%` lab/validation vs `68.22%` PlantDoc real-field (`-30.79 pp`), consistent with prior audit findings on `Corn_Gray_leaf_spot`, `Tomato_Bacterial_spot`, and `Potato_Early/Late_blight`.
3. **`pest_w3` & `nutrient_w4`:** Both pass finite-output and artifact checks, but **have ZERO external real-world `field_test` splits evaluated yet**. Nutrient model (`CoLeaf v2`) is coffee-leaf trained — must always be labeled **preliminary visual screening** (never replacing Soil Health Card lab tests!). Sulfur (`S`), Zinc (`Zn`), and Copper (`Cu`) remain honestly `coming_soon`.
4. **Runtime calibration drift note:** `pest_inference.py` uses `PEST_TEMPERATURE=0.95` while `wave3_pest_model_card.json` recorded `0.8616` (left untouched per strict rule — evaluate during field testing).

## 3. External Field-Testing Protocol (`AI-001`–`AI-004`)
| Track | Target Collection | Required Diversity | Labelling Standard | Acceptance Target |
| --- | --- | --- | --- | --- |
| **Disease (`v3.0`)** | Min `30` photos/class across weakest classes (`Corn_Gray_leaf_spot`, `Tomato_Bacterial_spot`, `Potato_Early/Late_blight`, `Mango_Bacterial_canker`) | Morning/noon/shade, soil/hand/sky backgrounds, early vs severe stage | Verified by ≥1 agronomist / KVK specialist | Lift PlantDoc/field Top-1 & track FP/FN on healthy leaves |
| **Pests (`Wave 3`)** | Min `40` field macro photos per class (`aphids`, `bollworms`, `caterpillars`, `fruit_flies`, `spider_mites`, `thrips`, `whiteflies`) + `50` non-pest negatives | Smartphone macro, leaf underside, fruit/stem, dust/glare | Entomologist verified | `>= 75%` Top-1, false-alarm rate `< 15%` on clean leaves |
| **Nutrients (`Wave 4`)** | Min `30` photos/class on **non-coffee** Indian crops (tomato, rice, wheat, maize, potato) + `50` healthy controls | Deficient vs disease-lookalike controls (e.g., viral yellowing vs N/Fe) | Soil/leaf-tissue lab report paired | Document cross-crop transfer honestly; calibrate confidence threshold |
| **Unsupported Rejection** | `100` non-crop images (humans, walls, UI screenshots, receipts, dry soil) | Mixed indoor/outdoor | Manual | `>= 95%` flagged `not_plant` / `low_confidence` |

**Status:** Protocol ready; **execution AWAITING real-world labelled field photos + agronomist review.**
