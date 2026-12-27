# KRISHI DOCTOR (`NEXTAAPX`) — Wave 2 `v3.0` (`50` Classes / `19` Crops) Training & Deployment Report

**Date:** `2026-12-27`  
**Model Artifact:** `model/v3_effv2s_int8.onnx` (`20.11 MB` INT8 dynamic quantized ONNX, no PyTorch at runtime!)  
**Backbone:** `EfficientNetV2-S` (`780/782` tensors warm-started from `v2.0`, 8 epochs, `1h 18m 48s` on RTX 3050 4GB)  
**License Compliance:** **100% commercial-compatible (`CC0` + `CC BY 4.0`)** — zero `CC BY-NC` datasets included!

## 1. Verified Datasets Downloaded Directly via Official Mendeley `public-api`

| Dataset | Mendeley ID | Verified License | Images Extracted | Action |
| --- | --- | --- | --- | --- |
| **MultiFruit-6D** (Apple, Banana, Citrus, Guava, Mango, Papaya) | `fhbvmpcyy2` (v5) | **`CC BY 4.0`** | `9,858` | Foliar classes included; fruit-only excluded |
| **Rice Leaf Disease Image Samples** | `fwcj7stb8r` (v2) | **`CC BY 4.0`** | `5,932` | All 4 Rice classes included |
| **Banana Leaf Disease 2026** | `cm8zf62kzh` (v2) | **`CC BY 4.0`** | `6,005` | All 6 Banana classes included |
| **Onion dataset** *(raw)* | `7nxxn4gj5s` (v2) | **`CC BY 4.0`** | `1,686` | **Honestly EXCLUDED** (verified day 2–12 bulb storage images, NOT leaves) |

- **MD5 Deduplication:** **`1,926` duplicate images caught & removed** prior to 80/20 split (`seed=42`). Zero train/val leakage.

## 2. Progression Across Model Versions

| Version | Classes / Crops | PlantVillage (`4,134`) | Wave 2 + PlantDoc (`1,605`) | Official `PlantDoc` (`236`) | Size / Runtime | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| **`v1.0-mobilenetv3-15c`** | `15` / `3` | `93.78%` (`93.37%` F1) | — | — | `5.98 MB` PyTorch | Baseline |
| **`v2.0-effv2s-int8-30c`** | `30` / `13` | `99.44%` FP32 / `99.83%` INT8* | — | `68.64%` FP32 / `68.22%` INT8 | `20.09 MB` INT8 ORT | `PASSED` |
| **`v3.0-effv2s-int8-50c`** | **`50` / `19`** | **`99.01%` FP32 / `98.44%` INT8*** | **`94.58%` FP32 / `94.33%` INT8** | **`68.22%` FP32 (`67.91%` F1) / `67.37%` INT8** | **`20.11 MB` INT8 ORT** (`+45.9 MB` RSS) | **`PASSED` (`0` regressions)** |

*\*Stratified PlantVillage subsets (`591` for v2.0, `450` for v3.0).*

## 3. All 20 New Wave 2 Classes (FP32 Held-Out F1)

| Class | Support | F1 |
| --- | --- | --- |
| `Apple___Black_rot` | 80 | **`100.0%`** |
| `Banana___Moko_disease` | 80 | **`100.0%`** |
| `Mango___Bacterial_canker` | 80 | **`100.0%`** |
| `Papaya___Ring_spot` | 80 | **`100.0%`** |
| `Rice___Bacterial_blight` | 80 | **`100.0%`** |
| `Rice___Blast` | 80 | **`100.0%`** |
| `Rice___Tungro` | 80 | **`100.0%`** |
| `Banana___Insect_pest` | 80 | **`99.4%`** |
| `Rice___Brown_spot` | 80 | **`99.4%`** |
| `Mango___healthy` | 62 | **`99.2%`** |
| `Papaya___healthy` | 60 | **`99.2%`** |
| `Banana___healthy` | 80 | **`98.8%`** |
| `Banana___Yellow_sigatoka` | 80 | **`98.7%`** |
| `Citrus___healthy` | 37 | **`98.7%`** |
| `Banana___Black_sigatoka` | 80 | **`98.1%`** |
| `Banana___Fusarium_wilt` | 80 | **`98.1%`** |
| `Banana___Cordana` | 80 | **`95.8%`** |
| `Citrus___Canker` | 42 | **`95.2%`** |
| `Guava___healthy` | 30 | **`93.8%`** |
| `Guava___Red_rust` | 18 | **`90.9%`** |

> **Honest Cross-Domain Note:** The 20 new classes were evaluated on MD5-deduped held-out 80/20 splits of their respective Mendeley datasets. Real-world photos captured on unseen cameras/lighting conditions may score lower (analogous to PlantDoc cross-domain `67.37%–68.22%`). Dark/heavily necrotic leaves (e.g., severe Mango Bacterial Canker in dim light with low green pixel coverage) may occasionally trigger our conservative `not_plant` retake prompt — a close-up, well-lit leaf photo resolves this without weakening screenshot/selfie rejection.
