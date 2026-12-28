# AI_MODEL_COVERAGE_REPORT — Independent Audit & Expansion Pipeline

**Date:** `2026-12-28` | **Model Weights Changed:** **NO** | **Cumulative ORT RSS:** **`128.2 MB`** (`TORCH_LOADED=False`)

| Model | File | Size | Classes | Val (Lab) Top-1 / F1 | Real-World `field_test` | Status |
| --- | --- | ---: | ---: | --- | --- | --- |
| **`v3.0-effv2s-int8-50c`** | `model/v3_effv2s_int8.onnx` | `20.11 MB` | `50` (`19` crops: `13` diseased + `6` healthy-only) | `99.01%` / `99.01%` (`n=4,134`) | **`68.22%`** (`n=236`, PlantDoc) | **PARTIALLY COMPLETED** (gate PASSED) |
| **`wave3-pests-effv2s-int8-7c`** | `model/wave3_pests_int8.onnx` | `20.06 MB` | `7` pests | `94.90%` / `93.41%` (`n=294`) | *Not verified* (`null`) | **EXPERIMENTAL** (gate FALSE) |
| **`wave4-nutrients-effv2s-int8-8c`** | `model/wave4_nutrients_int8.onnx` | `20.06 MB` | `8` nutrients (`S/Zn/Cu` excluded) | `84.97%` / `82.33%` (`n=173`) | *Not verified* (`null`) | **EXPERIMENTAL** (screening only, coffee-leaf trained) |

- **Lab vs Field Integrity:** Validation accuracy (`99.01%`) is NEVER shown as field accuracy (`68.22%`).
- **Expansion Pipeline Ready:** `ml_pipeline/01_verify_and_dedupe.py` → `07_train_yolo_pests.py` + `ml_pipeline/field_validation/evaluate_field_set.py` (strictly separates `S/Zn/Cu` in `future_eval_only/`).
- **Next Model Expansion Targets:** Modular crop-specific models for `wheat`, `mustard`, `sugarcane`, `cotton`, `chilli`, `onion`, `chickpea` (**BLOCKED** awaiting commercial-safe real-field labelled datasets + GPU run).
