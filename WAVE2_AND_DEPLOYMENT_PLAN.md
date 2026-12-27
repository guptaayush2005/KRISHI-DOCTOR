# KRISHI DOCTOR (NEXTAAPX) — Wave 2 Expansion & `EfficientNetV2-S` Production Hosting Plan

## 1. Hosting Decision for `EfficientNetV2-S` (`~77 MB` ONNX / `.pth`)

| Option | Cost | RAM / CPU | Cold Start | Best Fit |
| --- | --- | --- | --- | --- |
| **Render Free** *(current)* | `$0/mo` | `512 MB` RAM | ~30–60s sleep | Good for **`MobileNetV3-Small` (`6 MB`)**; tight for `EfficientNetV2-S` + FastAPI + PyTorch! |
| **Render Starter** *(1-click upgrade)* | `$7/mo` | `512 MB` (Standard: `2 GB` `$25/mo`) | **Zero sleep (Always-On)** | Smooth zero-downtime upgrade; keep TiDB Cloud MySQL & Vercel untouched. |
| **Hugging Face Spaces (Docker Basic)** | **`$0/mo`** | **`16 GB` RAM / 2 vCPU** | Light sleep after 48h | **Best free host for `EfficientNetV2-S` / ONNX / YOLO**! |
| **Google Cloud Run** | Pay-per-req free tier | Up to `2–4 GB` RAM | Fast (~2–4s) | Best auto-scaling SaaS production option. |

**Recommended path:** Keep **TiDB Cloud MySQL** + **Vercel frontend** exactly as-is; deploy **`v2.0` FastAPI + `EfficientNetV2-S`** on **Render Standard (`2 GB`)** or **Hugging Face Spaces (`16 GB` free RAM)**, then point Vercel's `VITE_API_BASE_URL` to it!

---

## 2. Wave 2 `CC BY 4.0` Expansion Checklist (Download Into `C:\kd_runs\raw_datasets\commercial\`)

All datasets below are verified **commercial-compatible open licenses (`CC BY 4.0` / `Apache 2.0`)**. Download original/raw archives manually in your browser (Mendeley requires browser click), place them under `C:\kd_runs\raw_datasets\commercial\<folder>\`, and run `ml_pipeline/01_verify_and_dedupe.py --commercial-only --skip-augmented`!

| Wave 2 Crop Group | Dataset | Official Source / DOI | License | Action |
| --- | --- | --- | --- | --- |
| **15 Crops / 45 Classes (Wheat, Cotton, Rice, Chilli, Sugarcane, Groundnut, Citrus, Papaya, Maize, Grapes, Soybean, etc.)** | **FC45DHLPD** | `https://doi.org/10.17632/ph9g2cfxwm.1` | **CC BY 4.0** | Drop raw folders under `commercial/fc45dhlpd/` (dedupe vs PlantVillage!) |
| **Apple, Banana, Citrus, Guava, Mango, Papaya** | **MultiFruit-6D** (`9,858` images) | `https://doi.org/10.17632/fhbvmpcyy2.5` | **CC BY 4.0** | Drop raw folders under `commercial/multifruit_6d/` |
| **Chilli & Onion** | **COLD Onion + Chilli** | `https://doi.org/10.17632/7nxxn4gj5s.3` | **CC BY 4.0** *(confirm archive LICENSE)* | Pathologist-validated Karnataka field images |
| **Rice** | **Rice Leaf Disease Image Samples** | `https://doi.org/10.17632/fwcj7stb8r.2` | **CC BY 4.0** | Drop under `commercial/rice_mendeley/` |
| **Brinjal (Eggplant)** | **Brinjal Leaf Disease** / **Eggplant Detection** | `https://doi.org/10.17632/6k94t3fydy.1` or `https://doi.org/10.17632/d3ypkphghb.2` | **CC BY 4.0** | Drop under `commercial/brinjal/` |
| **Banana** | **Banana Leaf Disease 2026** / **Banana v2** | `https://doi.org/10.17632/cm8zf62kzh.2` / `https://doi.org/10.17632/5nfjzntwd8.2` | **CC BY 4.0** | Drop under `commercial/banana/` |
| **Guava** | **GuavaLeafVision** (`1,050` orig) | `https://doi.org/10.17632/3m7gjpjm35.1` | **CC BY 4.0** | Exclude pre-augmented folder |
| **14 Vegetables (53 classes)** | **VegHealth14** (Bean, Bitter/Bottle/Ridge Gourd, Cabbage, Cauliflower, Cucumber, Chilli, Eggplant, Okra, Radish) | `data.mendeley.com` | **CC BY** | Exclude pre-augmented folders |
| **Bitter/Bottle Gourd, Cauliflower, Cucumber, Eggplant** | **BD Freshness & Disease** | `https://doi.org/10.17632/n67gctmjyj` | **CC BY 4.0** | Drop raw images only |
| **Coconut** | **Coconut Tree Disease** (`5,798` images) | `data.mendeley.com` (Patil et al.) | **CC BY 4.0** | 5 classes |
| **Watermelon** | **Watermelon Disease** (`1,155` orig) | `data.mendeley.com` (Nakib & Mridha) | **CC BY 4.0** | Exclude 5,775 aug folder |
| **Pineapple** | **Pineapple Leaf Disease** | `data.mendeley.com` (Raj et al.) | **CC BY 4.0** | 4 classes |
| **Papaya** | **Papaya Leaf Disease** (`2,500` raw) | `data.mendeley.com` | **CC BY 4.0** | Exclude 15,000 aug folder |

### Strictly Excluded From Commercial Splits (`research_only/`)
- `MangoLeafBD` (**`CC BY-NC 3.0`**)
- `Plant Pathology 2021 FGVC8` (Kaggle Competition Terms)
- `IP102` (Academic Only)
- `Pest24` (Academic Benchmark)

---

## 3. Running Wave 2 Locally on Your RTX 3050 GPU

Once any Wave 2 archive is extracted into `C:\kd_runs\raw_datasets\commercial\`:
```powershell
C:\kd_gpu_venv\Scripts\python.exe ml_pipeline\01_verify_and_dedupe.py --input C:\kd_runs\raw_datasets --out C:\kd_runs\w2_manifest.csv --commercial-only --skip-augmented
C:\kd_gpu_venv\Scripts\python.exe ml_pipeline\02_build_splits.py --manifest C:\kd_runs\w2_manifest.csv --field-source plantdoc --out C:\kd_runs\w2_splits --commercial-only
C:\kd_gpu_venv\Scripts\python.exe -u ml_pipeline\03_train.py --data C:\kd_runs\w2_splits --arch efficientnet_v2_s --epochs 15 --batch-size 16 --out C:\kd_runs\w2_effv2s
```
