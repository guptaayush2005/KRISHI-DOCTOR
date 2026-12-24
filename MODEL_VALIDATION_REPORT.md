# KRISHI DOCTOR — Real AI Model Validation Report

- **Evaluated At:** `2026-12-24 09:20 UTC`
- **Model Architecture:** `MobileNetV3-Small` (PyTorch)
- **Weights File:** `model/crop_disease_model.pth` (5.98 MB)
- **Validation Split:** `dataset/val/` (**4134** images across **15** classes)

## Overall Validation Metrics (Measured)
- **Top-1 Accuracy:** **93.78%** (3877/4134)
- **Macro Precision:** **93.25%**
- **Macro Recall:** **93.62%**
- **Macro F1-Score:** **93.37%**

## Per-Class Validation Breakdown

| Class | Images | Precision | Recall | F1-Score |
| --- | ---: | ---: | ---: | ---: |
| `Pepper__bell___Bacterial_spot` | 200 | 96.0% | 95.0% | 95.5% |
| `Pepper__bell___healthy` | 296 | 97.3% | 98.6% | 98.0% |
| `Potato___Early_blight` | 200 | 97.0% | 97.5% | 97.3% |
| `Potato___Late_blight` | 200 | 94.6% | 96.5% | 95.5% |
| `Potato___healthy` | 31 | 91.2% | 100.0% | 95.4% |
| `Tomato_Bacterial_spot` | 426 | 95.6% | 96.7% | 96.1% |
| `Tomato_Early_blight` | 200 | 75.7% | 79.5% | 77.6% |
| `Tomato_Late_blight` | 382 | 93.2% | 86.1% | 89.5% |
| `Tomato_Leaf_Mold` | 191 | 97.7% | 89.0% | 93.2% |
| `Tomato_Septoria_leaf_spot` | 355 | 95.3% | 90.7% | 92.9% |
| `Tomato_Spider_mites_Two_spotted_spider_mite` | 336 | 87.7% | 97.6% | 92.4% |
| `Tomato__Target_Spot` | 281 | 88.4% | 87.2% | 87.8% |
| `Tomato__Tomato_YellowLeaf__Curl_Virus` | 642 | 97.8% | 97.4% | 97.6% |
| `Tomato__Tomato_mosaic_virus` | 75 | 94.6% | 93.3% | 94.0% |
| `Tomato_healthy` | 319 | 96.6% | 99.1% | 97.8% |

## Known Limitations (Honest Disclosure)
- Trained on PlantVillage (`dataset/train/`), which consists mostly of controlled single-leaf images. Real-world field photos with harsh shadows, multiple overlapping leaves, mud, or cluttered backgrounds may show lower accuracy.
- Covers **15 classes across 3 crops** (Tomato, Potato, Bell Pepper). Unsupported crops must not be treated as reliable diagnoses.
- Always combine screening results with local Krishi Vigyan Kendra (KVK) confirmation before applying pesticides.
