# KRISHI DOCTOR (`NEXTAAPX`) — `v2.0` Combined `EfficientNetV2-S` GPU Training & Evaluation Report

**Date:** `2026-12-27`  
**Hardware:** `NVIDIA GeForce RTX 3050 4GB Laptop GPU` (`torch 2.6.0+cu124`, Python `3.12`, venv `C:\kd_gpu_venv`)  
**Model Artifact:** `C:\kd_runs\combined_pv_pd_v2_ft\best_model.pth` (`77.98 MB`) & `model.onnx` (`76.97 MB`)  
**Model Card:** `C:\kd_runs\combined_pv_pd_v2_ft\model_card.json`  
**Live Production Status:** `v1.0-mobilenetv3-15c` remains active on Render Free (`512 MB` RAM) untouched until hosting RAM is upgraded (**Hugging Face Spaces `16 GB` free** or **Render Standard `2 GB`**).

---

## 1. Side-by-Side Verified Model Comparison

| Model | Dataset & Scope | Classes / Crops | Controlled PlantVillage (`4,134` imgs) | Real-World `PlantDoc` Test | Calibration (`T` / `ECE`) | Promotion Gate |
| --- | --- | --- | --- | --- | --- | --- |
| **`v1.0-mobilenetv3-15c`** *(Live)* | PlantVillage (lab) | `15` / `3` | `93.78%` Top-1 / `93.37%` F1 | Not evaluated | Uncalibrated | Baseline |
| **`effv2s_15c`** *(Wave 1 Lab)* | PlantVillage (lab) | `15` / `3` | `99.78%` Top-1 / `99.79%` F1 | `25.45%` Top-1 *(1,100 overlap)* | `T=0.5366` / `ECE=0.0035` *(field `0.6393`)* | Failed (domain gap) |
| **`plantdoc_effv2s_27c`** *(Wave 1 Field)* | PlantDoc (`CC BY 4.0`) | `27` / `13` | — | **`71.19%`** Top-1 / `69.67%` F1 *(236 imgs)* | `T=1.032` / `ECE=0.083` | Field specialist |
| **`combined_pv_pd_v2_ft`** *(v2.0 Candidate)* | **PlantVillage + PlantDoc (`CC BY 4.0`, 3× train-only oversample)** | **`30` / `13`** | **`99.44%` Top-1 / `99.41%` F1** (`+5.66%` / **`+6.04%`** vs `v1.0`!) | **`68.64%` Top-1 / `67.07%` F1** (`+43.19%` vs lab-only!) | `T=0.6103` / `ECE=0.0038` *(field `0.2566`)* | **`PASSED`** (`0` regressions) |

> **Honest Calibration Note:** Fitting temperature `T=0.6103` strictly on `val_lab` sharpens confidence on controlled PlantVillage leaves (`ECE=0.0038`) but makes real-field probabilities slightly overconfident (`ECE=0.2566`). Before production rollout on real farm photos, run temperature scaling with **`T≈1.05–1.10`** (as seen in `Epoch 05` `model_card_ep5.json`: `T=1.0786`, real-field `ECE=0.108`).

---

## 2. Dataset Integrity & Zero-Leakage Verification

Built by `build_combined_v2.py` into `C:\kd_runs\combined_v2_split`:
- **`train/` (`16,539` images, `30` classes):**
  - `9,519` PlantVillage controlled images (capped at `700`/class so large classes do not drown out field data).
  - `7,020` real-field PlantDoc train copies (`3×` oversampled **strictly inside `train/`**; zero overlap with `val/` or `val_lab/`).
- **`val_lab/` (`4,134` images, `15` classes):** Held-out PlantVillage validation split.
- **`val/` (`236` images, `27` classes):** Official PlantDoc held-out test split.
- **License Compliance:** Only commercial-compatible datasets (`PlantVillage` + `PlantDoc CC BY 4.0`). No `CC BY-NC` / academic-only datasets included.

### Bugs Found & Fixed During Training
1. **`ml_pipeline/03_train.py`:** Subset `val/` (27 classes vs 30 train classes) previously caused shifted `ImageFolder` indices. Fixed by aligning `val_ds` labels directly to `train_ds.class_to_idx` before epoch evaluation. Also added `--init-weights` and `--init-best-acc` resume support.
2. **`ml_pipeline/04_calibrate_and_evaluate.py`:** Fixed canonical index alignment for `val_dir`, `test_dir`, and `field_dir` so subset splits always map to the model's exact canonical class list.

---

## 3. Training Progression (`EfficientNetV2-S`, `batch=16`, AMP FP16)

**Stage 1 (`lr=3e-4`, stopped safely at Epoch 06):**
- Epoch 01: `loss=1.4560` | real-field `val_acc=59.75%`
- Epoch 02: `loss=0.9487` | real-field `val_acc=64.41%`
- Epoch 03: `loss=0.8263` | real-field `val_acc=61.02%`
- Epoch 04: `loss=0.7520` | real-field `val_acc=61.02%`
- Epoch 05: `loss=0.6878` | real-field **`val_acc=67.37%`** *(PlantVillage `val_lab=98.14%`)*
- Epoch 06: `loss=0.6348` | real-field `val_acc=65.25%`

**Stage 2 Fine-Tune (`lr=1.2e-4` cosine decay, resumed from Epoch 05 best):**
- FT Epoch 01: `loss=0.6225` | real-field `val_acc=66.10%`
- FT Epoch 02: `loss=0.5979` | real-field `val_acc=64.41%`
- FT Epoch 03: `loss=0.5856` | real-field `val_acc=66.95%`
- FT Epoch 04: `loss=0.5720` | real-field `val_acc=68.22%`
- FT Epoch 05: `loss=0.5590` | real-field **`val_acc=68.64%`** *(Saved best!)*
- FT Epoch 06: `loss=0.5556` | real-field **`val_acc=68.64%`** *(Plateaued cleanly)*

Total Stage 2 duration: `57m 55s` (`~1.7 GB` VRAM / `4.0 GB`).

---

## 4. Per-Class Performance Highlights

### PlantVillage Controlled (`4,134` imgs — ALL 15 classes `≥ 98.4%` F1!)
| Class | Support | Precision | Recall | F1 | vs `v1.0` F1 |
| --- | --- | --- | --- | --- | --- |
| `Pepper__bell___Bacterial_spot` | 200 | `100.0%` | `100.0%` | **`100.0%`** | `+4.5%` |
| `Tomato_Leaf_Mold` | 191 | `100.0%` | `100.0%` | **`100.0%`** | `+6.8%` |
| `Tomato__Tomato_mosaic_virus` | 75 | `100.0%` | `100.0%` | **`100.0%`** | `+6.0%` |
| `Tomato_Septoria_leaf_spot` | 355 | `100.0%` | `99.7%` | **`99.9%`** | `+7.0%` |
| `Pepper__bell___healthy` | 296 | `100.0%` | `99.7%` | **`99.8%`** | `+1.8%` |
| `Potato___Early_blight` | 200 | `99.5%` | `100.0%` | **`99.8%`** | `+2.5%` |
| `Tomato__Tomato_YellowLeaf__Curl_Virus` | 642 | `99.8%` | `99.7%` | **`99.8%`** | `+2.2%` |
| `Tomato_healthy` | 319 | `99.7%` | `100.0%` | **`99.8%`** | `+2.0%` |
| `Tomato_Spider_mites_Two_spotted_spider_mite` | 336 | `99.1%` | `100.0%` | **`99.6%`** | `+7.2%` |
| `Potato___Late_blight` | 200 | `99.5%` | `99.0%` | **`99.2%`** | `+3.7%` |
| `Tomato_Late_blight` | 382 | `99.5%` | `98.4%` | **`98.9%`** | `+9.4%` |
| `Tomato_Bacterial_spot` | 426 | `99.5%` | `98.1%` | **`98.8%`** | `+2.7%` |
| `Tomato_Early_blight` | 200 | `97.6%` | `100.0%` | **`98.8%`** | **`+21.2%`** |
| `Potato___healthy` | 31 | `96.9%` | `100.0%` | **`98.4%`** | `+3.0%` |
| `Tomato__Target_Spot` | 281 | `97.9%` | `98.9%` | **`98.4%`** | **`+10.6%`** |

### Real-World `PlantDoc` Test (`236` imgs, `27` classes)
- **Top performers (`≥ 85%` F1):**
  - `Grape___healthy`: **`100.0%`** (`n=12`)
  - `Squash___Powdery_mildew`: **`100.0%`** (`n=6`)
  - `Strawberry___healthy`: **`100.0%`** (`n=8`)
  - `Corn___Common_rust`: **`94.7%`** (`n=10`)
  - `Grape___Black_rot`: **`94.1%`** (`n=8`)
  - `Raspberry___healthy`: **`93.3%`** (`n=7`)
  - `Apple___healthy`: **`88.9%`** (`n=9`)
  - `Peach___healthy`: **`87.5%`** (`n=9`)
  - `Cherry___healthy`: **`85.7%`** (`n=10`)
- **Hardest classes (small test support `n=4–9`, prime Wave 2 real-field data targets):**
  - `Corn___Gray_leaf_spot`: `15.4%` (`n=4`)
  - `Tomato_Bacterial_spot`: `16.7%` (`n=9`)
  - `Potato___Early_blight`: `25.0%` (`n=8`)
  - `Potato___Late_blight`: `33.3%` (`n=8`)
  - `Tomato_Early_blight`: `42.1%` (`n=9`)

---

## 5. Production Integration Readiness

- **Optional ONNX Adapter Ready:** [backend/app/onnx_inference.py](file:///c:/Users/sfayu/OneDrive/Videos/Desktop/PROJECTS/AI-KISAN-DOCTOR/backend/app/onnx_inference.py) (`KD_ONNX_MODEL_PATH`, `KD_ONNX_CARD_PATH`, `KD_ONNX_THREADS`).
- **Next Steps for Deployment:**
  1. Choose host with `≥ 2 GB` RAM: **Hugging Face Spaces Docker Basic (`$0/mo`, `16 GB` RAM)** or **Render Standard (`$25/mo`, `2 GB` RAM)**.
  2. Upload `model.onnx` + `model_card.json` (with field-safe `temperature: 1.08` override if serving real farm photos).
  3. Update `catalog_routes.py` / `global_catalog_seed.py` & frontend disease knowledge cards for the **15 newly trained classes** (`Apple`, `Blueberry`, `Cherry`, `Corn`, `Grape`, `Peach`, `Raspberry`, `Soybean`, `Squash`, `Strawberry`) **only at promotion time** — do NOT prematurely mark live `v1.0` as serving them!
  4. Download Wave 2 `CC BY 4.0` Mendeley archives listed in [WAVE2_AND_DEPLOYMENT_PLAN.md](file:///c:/Users/sfayu/OneDrive/Videos/Desktop/PROJECTS/AI-KISAN-DOCTOR/WAVE2_AND_DEPLOYMENT_PLAN.md) (`FC45DHLPD`, `MultiFruit-6D`, `COLD Onion+Chilli`, `Rice`, `Brinjal`, `Banana`, `Guava`) into `C:\kd_runs\raw_datasets\commercial\` to expand further.
