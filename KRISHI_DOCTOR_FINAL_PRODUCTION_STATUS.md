# AI KISAN DOCTOR / KRISHI DOCTOR — Final Production Status (NEXTAAPX)

> **Updated:** 2026-12-31 • **Live Stack:** Vercel + Render Free (`512 MB` RAM, LRU ONNX Pool) + TiDB Cloud MySQL (TLS)
> **Live Totals:** **`65 / 77` TRAINED crops (`84.4%`)** • **`12` COMING SOON** • **`257` real AI classes** (`242` disease/healthy + `7` pests + `8` nutrients) across **`15` live `EfficientNetV2-S INT8` ONNX models**!

---

## 1. Live URLs & Infrastructure
- **Frontend (Vercel):** https://krishi-doctor-sigma.vercel.app (`/crops`, `/unified-scan`, `/transparency`, `/scan`, `/pests`, `/nutrients`)
- **Backend (Render Free Docker):** https://krishi-doctor-api-849y.onrender.com (Service ID: `srv-dcmfng6i0phs738cfh40`)
- **Memory Protection:** `backend/app/onnx_pool.py` bounded LRU session pool (`KD_MAX_ORT_SESSIONS=3`, `KD_ONNX_THREADS=2`) keeps Render Free `512 MB` safe across all 15 ONNX models.
- **Database:** TiDB Cloud MySQL (TLS, `utf8mb4`, `45` tables, `172` indexes, `48` FKs). Live schema NOT stamped via Alembic yet (awaiting verified backup + explicit approval).
- **GitHub:** https://github.com/guptaayush2005/KRISHI-DOCTOR

---

## 2. All 15 Live `EfficientNetV2-S INT8` ONNX Models (100% Real Data, Zero Fabricated Metrics)

| Model | Artifact | Classes | Crops Covered | INT8 Val Top-1 | Macro F1 | External `field_test` | Size | License |
|---|---|---:|---|---:|---:|---|---:|---|
| `v3.0-effv2s-int8-50c` | `v3_effv2s_int8.onnx` | 50 | 20 crops (Tomato, Potato, Bell Pepper, Rice, Maize, Apple, Banana, Mango, Grapes, Guava, Papaya, Citrus, Peach, Strawberry, Blueberry, Cherry, Raspberry, Pumpkin, Soybean*) | 99.01% | — | **68.22%** (PlantDoc, n=236) | ~20.1 MB | CC0 / CC BY 4.0 |
| `wave3-pests-int8-7c` | `wave3_pests_int8.onnx` | 7 | 7 insect pests | 94.90% | — | Pending (`null`) | — | CC BY 4.0 |
| `wave4-nutrients-int8-8c` | `wave4_nutrients_int8.onnx` | 8 | Coffee-leaf visual nutrient screener (B, Ca, Fe, Mg, Mn, N, P, K) | 84.97% | — | Pending (`null`) | — | CC BY 4.0 |
| `wave6a-effv2s-int8-21c` | `wave6a_crops_int8.onnx` | 21 | Wheat (3), Sugarcane (8), Cotton (5), Groundnut (5) | 98.86% | — | **50.00%** w/hint (DigiGreen, n=48) | 23.28 MB | CC BY 4.0 |
| `wave6b-effv2s-int8-40c` | `wave6b_veg_int8.onnx` | 40 | Brinjal (5), Okra (3), Green Chilli (4), Cabbage (4), Cauliflower (3), Cucumber (4), Bottle Gourd (3), Bitter Gourd (4), Ridge Gourd (4), Radish (3), Beans (3) | 90.89% *(v2)* | 88.25% *(v1)* | **67.92%** w/hint (DigiGreen, n=106; **+16.03%**!) | 23.31 MB | CC BY 4.0 |
| `wave6c-effv2s-int8-24c` | `wave6c_crops_int8.onnx` | 24 | Black Gram (5), Coconut (5, no healthy), Jute (3), Sunflower (5), Tea (6) | 97.26% | 97.70% | Pending (`null`) | 23.29 MB | CC BY 4.0 |
| `wave6d-effv2s-int8-12c` | `wave6d_crops_int8.onnx` | 12 | Onion (2 binary), Pineapple (2), Turmeric (4), Watermelon (4) | 98.89% *(v2)* | 99.68% *(v1)* | **57.89%** (DigiGreen, n=19; **+15.78%**!) | 23.27 MB | CC BY 4.0 |
| `wave6e-effv2s-int8-12c` | `wave6e_crops_int8.onnx` | 12 | Mustard (4 severity), Spinach (5), Coffee (3) | 78.39% | 79.75% | **8.00%** (DigiGreen, n=25; v2 rejected 0%) | 23.27 MB | CC BY 4.0 |
| `wave6f-effv2s-int8-10c` | `wave6f_crops_int8.onnx` | 10 | Sesame (4), Sorghum (6) | 98.49% | 98.49% | Pending (`null`) | 23.27 MB | CC BY 4.0 |
| `wave6g-effv2s-int8-15c` | `wave6g_crops_int8.onnx` | 15 | Pigeon Pea (4), Green Gram (3, small raw n=24), Broccoli (3), Aloe Vera (5) | 86.79% | 90.21% | Pending (`null`) | 23.27 MB | CC BY 4.0 |
| `wave6h-effv2s-int8-15c` | `wave6h_crops_int8.onnx` | 15 | Peas (9), Litchi (6) | 99.37% | 99.56% | Pending (`null`) | 23.27 MB | CC BY 4.0 |
| `wave6i-effv2s-int8-4c` | `wave6i_crops_int8.onnx` | 4 | Rubber (4) *(single-garden dataset)* | 100.00% | 100.00% | Pending (`null`) | 23.26 MB | CC BY 4.0 |
| `wave6j-effv2s-int8-9c` | `wave6j_crops_int8.onnx` | 9 | Garlic (2), Tulsi (4), Barley (3) | 99.56% | 99.63% | Pending (`null`) | 23.27 MB | CC BY 4.0 |
| `wave6k-effv2s-int8-15c` | `wave6k_crops_int8.onnx` | 15 | Pearl Millet/Bajra (4), Black Pepper (9), Pear (2) | 96.51% | 94.56% | Pending (`null`) | 23.27 MB | CC BY 4.0 |
| `wave6l-effv2s-int8-15c` | `wave6l_crops_int8.onnx` | 15 | Lentil/Masoor (4), Lettuce (6), Pomegranate (5) | 91.48% | 81.20%* | Pending (`null`) | 25.51 MB | CC BY 4.0 / Apache-2.0 |

**Quantization Recipe (`CAND_A`):** Dynamic `QUInt8` (`per_channel=False`) excluding first `8` and last `4` Conv nodes — preserves accuracy (`0.00%` to `-0.26%` drop vs FP32 on most waves) at `~23.3 MB` & `~76–87 ms/img` CPU.

---

## 3. Known Limitations & Honest Gaps
- **External Field Validation (Real Indian Photos):** `v3.0` (`PlantDoc 68.22%`, `DigiGreen 44.03% w/hint`), `wave6a` (`50.00% w/hint`), `wave6b v2` (`67.92% w/hint`, **up from 51.89%**), `wave6d v2` (`57.89%`, **up from 42.11%**), `wave6e` (`8.00%`; `v2` candidate rejected honestly at `0.0%` gain), and `pest_w3` (`28.35%` on wide leaf photos; `Aphids 76.1%`). Remaining waves (`6C, 6F–6L`) and `nutrient_w4` have `field_test: null` pending multi-state smartphone imagery.
- **Small Raw Support / Harder Classes:**
  - `Green_gram` (3 classes): small raw val support (`n=24` total); `MYMV` (12 raw) honestly excluded.
  - `Peas___Leaf_roll_virus` & `Peas___Stem_rot`: `n=8` val each.
  - `Wave 6E` `Mustard` severity grading (`moderate` vs `mild`/`severe`): `78.39%` Top-1 (`96.33%` Top-3).
  - `Wave 6B` `Brinjal___White_mold` (`28.6%` F1), `Cabbage___Black_rot` (`62.5%` F1).
  - `Wave 6G` `Aloe_vera___Sunburn` (`65.5%` F1).
  - `Wave 6I` `Rubber` (`100.0%` val): single-garden collection — multi-farm `field_test` needed.
  - `Wave 6K` `Pearl_millet` (`Downy_mildew` & `healthy`: n=6 val each; `Leaf_blight` skipped n=9 raw) & `Pear___diseased` (`70.0%` F1, n=10 val).
  - `Wave 6L` `NO_DW_Q8_16` excluded 30 depthwise (`group>1`) + first 16 + last 4 Conv nodes to prevent dynamic INT8 collapse (`55.14% -> 91.48%`, `FP32: 94.21%`). `Pomegranate`: `98.3%–100.0%` F1; `Lentil`: `84.5%–94.2%` F1; `Lettuce` diseased classes have small raw support (`n=15–30`, `Wilt_and_leaf_blight` skipped `n=6` raw).
- **12 Remaining `COMING SOON` Crops** (clean, non-augmented `CC BY 4.0` leaf-disease datasets not yet available/verified):
  - **Food Grains (3):** Oats, Finger Millet (Ragi), Rye
  - **Vegetables (3):** Carrot, Beetroot, Sweet Potato *(unlabeled raw)*
  - **Fruits (1):** Muskmelon
  - **Cash Crops (2):** Tobacco, Cocoa *(Roboflow augmented)*
  - **Pulses (1):** Chickpea (Chana — last Priority-12 crop)
  - **Spices (2):** Ginger, Cardamom

---

## 4. Remaining External Configuration Checklist (Requires User Credentials / Hardware)
1. **Cloudflare R2 / S3 Persistent Storage (`OPS-001`):** Set `STORAGE_BACKEND=s3`, `S3_ENDPOINT_URL`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_BUCKET_NAME`, `S3_PRIVATE_BUCKET`, `S3_REGION=auto` on Render (adapter already implemented & unit-tested).
2. **TiDB Production Alembic Stamp (`DB-001`):** Take a verified TiDB snapshot backup FIRST, then approve `alembic stamp 0001_baseline`.
3. **Android Signed Release APK (`MOB-001`):** Supply real Firebase `google-services.json`, release keystore (never commit secrets!), and run physical device QA.
4. **External Field Testing:** Collect smartphone photos for Wave `6A–6J`, `pest_w3`, `nutrient_w4` (`S/Zn/Cu` nutrient classes remain coming soon).
5. **Local Raw Dataset Cleanup (Optional):** `C:\kd_runs\wave6*_raw` currently holds `~50 GB` of extracted raw images (safe to delete anytime if you want to reclaim disk space; keep `model/` in repo!).
