# External Field-Image Annotation Guidelines & Dataset Layout

**Purpose:** Collect unbiased, real-world smartphone images for validating **`wave3_pests_int8.onnx` (7 pests)** and **`wave4_nutrients_int8.onnx` (8 nutrients)** before promoting `promotion_gate` from `false` to `true`.

## Required Directory Structure
```text
field_datasets/
  pests/
    aphids/  bollworms/  caterpillars/  fruit_flies/  spider_mites/  thrips/  whiteflies/
    negatives_clean_leaf/   (50+ clean leaves for false-alarm check)
  nutrients/
    boron/  calcium/  iron/  magnesium/  manganese/  nitrogen/  phosphorus/  potassium/
    healthy_control/        (50+ healthy leaves)
    future_eval_only/       (DO NOT add to live model classes until trained & verified!)
      sulfur/  zinc/  copper/
```

## Labelling & Diversity Rules
1. **Ground truth:** Pests verified by an entomologist/KVK expert; nutrients paired with a **Soil Health Card / leaf-tissue lab test** (visual symptoms alone can mimic viral disease!).
2. **Diversity per class:** Morning, noon, and shade lighting; smartphone macro & normal distance; leaf top/underside; soil/hand/foliage backgrounds; early vs severe stage.
3. **Zero leakage:** Do NOT include images downloaded from the Mendeley training archives (`s62zm6djd2`, `ysk546n9np`, `brfgw46wzb`).
4. **S / Zn / Cu strict rule:** Store Sulfur, Zinc, and Copper photos ONLY under `future_eval_only/`. Never mark them as supported in the live UI/model until real training + independent evaluation passes.

## Running Evaluation
```bash
python ml_pipeline/field_validation/evaluate_field_set.py --task pests --data-dir field_datasets/pests --out-json reports/pests_field_eval.json
python ml_pipeline/field_validation/evaluate_field_set.py --task nutrients --data-dir field_datasets/nutrients --out-json reports/nutrients_field_eval.json
```
