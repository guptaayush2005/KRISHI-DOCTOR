# KRISHI DOCTOR (`NEXTAAPX`) — Wave 4 AI Nutrient Deficiency Report

**Date:** `2026-12-28`  
**Model Version:** `wave4-nutrients-effv2s-int8-8c`  
**Artifact:** `model/wave4_nutrients_int8.onnx` (`20.06 MB` INT8 dynamic quantized ONNX, no PyTorch!)  
**Combined Triple-Model ORT RSS (`v3.0` 50c Disease + `Wave 3` 7 Pests + `Wave 4` 8 Nutrients):** **`187.5 MB`** (`+30.1 MB` incremental RAM — fits comfortably inside `$0/month` Render Free `512 MB` RAM!)

## 1. Dataset & Scientific Honesty (`100% CC BY 4.0`)

- **Source:** **CoLeaf v2** (`https://doi.org/10.17632/brfgw46wzb`, Mendeley Data `brfgw46wzb`, **`CC BY 4.0`**) — 8 clean single-nutrient ZIP archives (`nitrogen-N`, `phosphorus-P`, `potasium-K`, `calcium-Ca`, `magnesium-Mg`, `iron-Fe`, `boron-B`, `manganese-Mn`).
- **MD5 Deduplication:** `33` duplicates removed → **`690` train / `173` val** (`seed=42`, stratified 80/20, resized to 512px JPEGs).
- **Important Shortcut-Bias Catch:** `healthy.zip` contained only `6` unique images (`train=0`), so `healthy` was cleanly **dropped** rather than mixing cross-species healthy leaves. At runtime, `/api/nutrients/scan` runs `v3.0`'s healthy check first and only invokes the nutrient specialist on stressed leaves.
- **Honestly `coming_soon` (3/11):** **Sulfur (`S`), Zinc (`Zn`), and Copper (`Cu`)** remain `coming_soon` until dedicated single-nutrient `CC BY 4.0` datasets are verified.

## 2. Measured Evaluation (`EfficientNetV2-S`, 25 epochs, warm-started from `v2.0`, `17m 56s` on RTX 3050)

- **FP32 Overall:** **`84.97%` Top-1** (`147/173`), **`82.33%` Macro F1**, **`ECE=0.0729`** (`T=1.1223`)
- **INT8 ONNX Overall:** **`82.66%` Top-1** (`143/173`), **`72.7 ms/img` CPU**, **`20.06 MB`**

| Nutrient Key | Symbol | Support | Precision | Recall | F1 (FP32) |
| --- | --- | --- | --- | --- | --- |
| **`phosphorus`** | `P` | 45 | `95.6%` | `95.6%` | **`95.6%`** |
| **`boron`** | `B` | 20 | `76.9%` | `100.0%` | **`87.0%`** |
| **`calcium`** | `Ca` | 32 | `92.6%` | `78.1%` | **`84.7%`** |
| **`potassium`** | `K` | 19 | `93.3%` | `73.7%` | **`82.4%`** |
| **`iron`** | `Fe` | 12 | `90.0%` | `75.0%` | **`81.8%`** |
| **`manganese`** | `Mn` | 16 | `81.2%` | `81.2%` | **`81.2%`** |
| **`nitrogen`** | `N` | 13 | `63.2%` | `92.3%` | **`75.0%`** |
| **`magnesium`** | `Mg` | 16 | `73.3%` | `68.8%` | **`71.0%`** |

> **Agronomic Disclaimer:** Visual screening on coffee leaves is preliminary only. Always confirm suspected nutrient deficiencies with a **Soil Health Card** / laboratory soil test before applying chemical fertilizers.
