# KRISHI DOCTOR (NEXTAAPX) — Real RTX 3050 GPU Training Report (Wave 1)

**Executed At:** `2026-12-27`  
**Hardware:** `NVIDIA GeForce RTX 3050 4GB Laptop GPU` (`PyTorch 2.6.0+cu124`, `C:\kd_gpu_venv`, Python `3.12.0`)  
**Production Rule Respected:** Live production model **`v1.0-mobilenetv3-15c`** remains **UNTOUCHED** (`is_active=True`). No model promoted or pushed without user authorization.

---

## 1. Side-by-Side Real Measured Results

| Model | Dataset & License | Crops / Classes | Controlled Val Top-1 | Controlled Val Macro F1 | Real-World `PlantDoc` Field Top-1 | ECE | Artifact |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| **`v1.0-mobilenetv3-15c`** *(Live Baseline)* | PlantVillage (`CC0` mirror) | 3 / 15 | **93.78%** | **93.37%** | *(not evaluated)* | — | `model/crop_disease_model.pth` (`5.98 MB`) |
| **`effv2s_15c`** *(Trained)* | PlantVillage (`4,134` val) | 3 / 15 | **99.78%** (`+6.00%`) | **99.79%** (`+6.42%`) | **25.45%** (`1,100` unseen field photos; `18.23%` F1) | `0.0035` (val) / `0.6393` (field) | `C:\kd_runs\effv2s_15c\model.onnx` (`76.90 MB`) |
| **`plantdoc_effv2s_27c`** *(Trained)* | **PlantDoc (`CC BY 4.0`, `2,578` total; `27` classes)** | **13 / 27** | — *(real-field only)* | — | **71.19%** (`236` test; **69.67% Macro F1**) | **`0.083`** (`T = 1.032`) | `C:\kd_runs\plantdoc_effv2s_27c\model.onnx` (`76.96 MB`) |

---

## 2. Key Scientific Finding (Lab-to-Field Domain Gap)
- **`effv2s_15c`** crushed the baseline on controlled PlantVillage validation (**`93.78% → 99.78%`**, with `Tomato_Early_blight` jumping **`77.6% → 98.5%` F1**!).
- However, when tested on **`1,100` completely unseen unconstrained field photos** from `PlantDoc`, lab-only `effv2s_15c` dropped to **`25.45%` Top-1 (`18.23%` Macro F1)** — proving why independent real-world field testing is mandatory.
- Training directly on real-world **`PlantDoc` (`CC BY 4.0`)** jumped real-world accuracy to **`71.19%` Top-1 (`69.67%` Macro F1)** across **13 crops / 27 classes** (`+45.74%` real-world gain!).

### `plantdoc_effv2s_27c` Highlights (`n = 236` official test split)
- **Top 5 Classes:** `Squash Powdery mildew leaf` (`100.0%` F1), `grape leaf` (`100.0%` F1), `Strawberry leaf` (`94.1%` F1), `grape leaf black rot` (`94.1%` F1), `Raspberry leaf` (`92.3%` F1).
- **Bottom 5 Classes (small test support `n=4–12`):** `Corn Gray leaf spot` (`0.0%`, `n=4`), `Potato leaf late blight` (`35.3%`, `n=8`), `Potato leaf early blight` (`36.4%`, `n=8`), `Tomato leaf bacterial spot` (`37.5%`, `n=9`), `Corn leaf blight` (`44.4%`, `n=12`).

---

## 3. Code Bug Fixed During Evaluation
- **`ml_pipeline/04_calibrate_and_evaluate.py`:** Fixed a label-index alignment bug when evaluating a model trained on `N` classes against a `field_test` directory containing a subset (`M < N`) of classes (`ImageFolder` previously shifted class indices). Now remaps `field_ds.classes` cleanly to the model's canonical `classes` index list.

---

## 4. Recommended Next Step Before Promoting to Production
1. **Combine `PlantVillage` + `PlantDoc`** (weighted real-field sampling!) to train a unified **`v2.0` model** that stays **`>95%` on clean leaves AND `>75%` on real farm photos**.
2. Keep `MobileNetV3-Small` option if targeting **Render Free (`512 MB` RAM)**; use **`EfficientNetV2-S` ONNX (`76.9 MB`)** on **Render Starter (`2 GB+` RAM)** or Cloud Run.
3. Add **CC BY 4.0** Mendeley datasets (`Chilli`, `Brinjal`, `Cotton`, `Wheat`, `Rice`, `Mango`, `Coconut`, `Nutrients`) into `C:\kd_runs\raw_datasets\commercial\` and run the exact same pipeline on `C:\kd_gpu_venv`.
