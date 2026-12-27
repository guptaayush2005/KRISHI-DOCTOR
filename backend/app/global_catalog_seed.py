"""Idempotent seed for the Global AI Crop Intelligence Registry (Wave 0).

STRICT HONESTY POLICY:
- Only the 3 crops & 15 PlantVillage classes actually trained in model/crop_disease_model.pth
  are marked support_status="trained".
- All other global crops are strictly marked support_status="coming_soon" (0 in_testing).
- Validation metrics match MODEL_VALIDATION_REPORT.md verbatim (evaluated 2026-12-24).
"""

import json
import logging
from sqlalchemy.orm import Session

from .models import (
    CropCatalog,
    CropDiseaseMap,
    DatasetSource,
    DatasetVersion,
    DiseaseCatalog,
    ModelClassMetric,
    ModelVersion,
)

logger = logging.getLogger("krishi_doctor.catalog_seed")

VERIFIED_DATASETS = [
    {
        "dataset_key": "plantvillage",
        "name": "PlantVillage Dataset",
        "focus": "Controlled single-leaf plant disease classification (14 crops, 38 classes)",
        "approx_scale": "54,000+ images",
        "official_url": "https://github.com/spMohanty/PlantVillage-Dataset",
        "license_name": "CC0 1.0 Universal (Public Domain)",
        "commercial_allowed": True,
        "attribution_text": "Hughes & Salathé (2015); spMohanty/PlantVillage-Dataset. Current v1.0 model uses 15 Tomato/Potato/Bell Pepper classes.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "plantdoc",
        "name": "PlantDoc Dataset",
        "focus": "Real-world unconstrained field plant disease detection & classification",
        "approx_scale": "2,500+ images (13 species)",
        "official_url": "https://github.com/pratikkayal/PlantDoc-Dataset",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Singh et al. (2020), PlantDoc: A Dataset for Visual Plant Disease Detection. Planned for Wave 1 real-field fine-tuning.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "plant_pathology_2021",
        "name": "Plant Pathology 2021 — FGVC8",
        "focus": "Real-world apple foliar multi-label disease imagery",
        "approx_scale": "23,000+ RGB images",
        "official_url": "https://www.kaggle.com/c/plant-pathology-2021-fgvc8",
        "license_name": "Kaggle Competition Terms (verify commercial rights)",
        "commercial_allowed": False,
        "attribution_text": "CVPR FGVC8 challenge dataset. Verify license terms prior to any commercial deployment.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "ip102",
        "name": "IP102 Insect Pest Dataset",
        "focus": "Large-scale agricultural insect pest recognition (102 pest classes)",
        "approx_scale": "75,000+ images (~19,000 bboxes)",
        "official_url": "https://github.com/xpwu95/IP102",
        "license_name": "Academic / Research Usage Terms",
        "commercial_allowed": False,
        "attribution_text": "Wu et al. (CVPR 2019). Research benchmark; commercial rights require separate review.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "ai_challenger_2018",
        "name": "AI Challenger 2018 (PDR2018)",
        "focus": "Complex field crop disease & severity classification (10 crops, 61 classes)",
        "approx_scale": "50,000+ images",
        "official_url": "https://github.com/aic-pdr",
        "license_name": "Non-Commercial Competition Terms",
        "commercial_allowed": False,
        "attribution_text": "Not approved for commercial production models without explicit license clearance.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "cgiar_open",
        "name": "CGIAR Open Repositories (GARDIAN / Dataverse)",
        "focus": "Smallholder field crop surveillance (banana, cassava, maize, rice)",
        "approx_scale": "Varies per collection",
        "official_url": "https://www.cgiar.org/",
        "license_name": "Typically CC BY 4.0 (verify per dataset)",
        "commercial_allowed": True,
        "attribution_text": "Verify individual collection metadata on GARDIAN / Harvard Dataverse before ingestion.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "fao_agrovoc",
        "name": "FAO AGROVOC & Crop Standards",
        "focus": "Multilingual agricultural taxonomy & disease ontology standards (metadata only)",
        "approx_scale": "Standardized ontology",
        "official_url": "https://www.fao.org/agrovoc/",
        "license_name": "Open Public-Good Metadata",
        "commercial_allowed": True,
        "attribution_text": "Used for standardized multilingual crop & pathogen taxonomy naming.",
        "verified_at": "2026-12-26",
    },
]

# Exact measured per-class metrics from MODEL_VALIDATION_REPORT.md (2026-12-24 09:20 UTC)
V1_CLASS_METRICS = [
    ("Pepper__bell___Bacterial_spot", 200, 96.0, 95.0, 95.5),
    ("Pepper__bell___healthy", 296, 97.3, 98.6, 98.0),
    ("Potato___Early_blight", 200, 97.0, 97.5, 97.3),
    ("Potato___Late_blight", 200, 94.6, 96.5, 95.5),
    ("Potato___healthy", 31, 91.2, 100.0, 95.4),
    ("Tomato_Bacterial_spot", 426, 95.6, 96.7, 96.1),
    ("Tomato_Early_blight", 200, 75.7, 79.5, 77.6),
    ("Tomato_Late_blight", 382, 93.2, 86.1, 89.5),
    ("Tomato_Leaf_Mold", 191, 97.7, 89.0, 93.2),
    ("Tomato_Septoria_leaf_spot", 355, 95.3, 90.7, 92.9),
    ("Tomato_Spider_mites_Two_spotted_spider_mite", 336, 87.7, 97.6, 92.4),
    ("Tomato__Target_Spot", 281, 88.4, 87.2, 87.8),
    ("Tomato__Tomato_YellowLeaf__Curl_Virus", 642, 97.8, 97.4, 97.6),
    ("Tomato__Tomato_mosaic_virus", 75, 94.6, 93.3, 94.0),
    ("Tomato_healthy", 319, 96.6, 99.1, 97.8),
]

# Global crop catalog: (crop_key, name_en, name_hi, scientific_name, category, status, region_tags)
GLOBAL_CROPS = [
    # TRAINED (3)
    ("tomato", "Tomato", "टमाटर", "Solanum lycopersicum", "vegetable", "trained", "Global, India"),
    ("potato", "Potato", "आलू", "Solanum tuberosum", "vegetable", "trained", "Global, India"),
    ("bell_pepper", "Bell Pepper (Capsicum)", "शिमला मिर्च", "Capsicum annuum", "vegetable", "trained", "Global, India"),

    # A. FOOD GRAINS (coming_soon)
    ("rice", "Rice (Paddy)", "धान / चावल", "Oryza sativa", "food_grain", "coming_soon", "Asia, Global"),
    ("wheat", "Wheat", "गेहूँ", "Triticum aestivum", "food_grain", "coming_soon", "Global, India"),
    ("maize", "Maize (Corn)", "मक्का", "Zea mays", "food_grain", "coming_soon", "Global, India"),
    ("barley", "Barley", "जौ", "Hordeum vulgare", "food_grain", "coming_soon", "Global, India"),
    ("oats", "Oats", "जई", "Avena sativa", "food_grain", "coming_soon", "Global"),
    ("sorghum", "Sorghum (Jowar)", "ज्वार", "Sorghum bicolor", "food_grain", "coming_soon", "India, Africa"),
    ("pearl_millet", "Pearl Millet (Bajra)", "बाजरा", "Cenchrus americanus", "food_grain", "coming_soon", "India, Africa"),
    ("finger_millet", "Finger Millet (Ragi)", "रागी", "Eleusine coracana", "food_grain", "coming_soon", "India, Africa"),
    ("rye", "Rye", "राई (अनाज)", "Secale cereale", "food_grain", "coming_soon", "Europe, Global"),

    # B. VEGETABLES (coming_soon)
    ("onion", "Onion", "प्याज़", "Allium cepa", "vegetable", "coming_soon", "Global, India"),
    ("garlic", "Garlic", "लहसुन", "Allium sativum", "vegetable", "coming_soon", "Global, India"),
    ("brinjal", "Brinjal / Eggplant", "बैंगन", "Solanum melongena", "vegetable", "coming_soon", "India, Asia"),
    ("cabbage", "Cabbage", "पत्तागोभी", "Brassica oleracea var. capitata", "vegetable", "coming_soon", "Global, India"),
    ("cauliflower", "Cauliflower", "फूलगोभी", "Brassica oleracea var. botrytis", "vegetable", "coming_soon", "Global, India"),
    ("broccoli", "Broccoli", "ब्रोकली", "Brassica oleracea var. italica", "vegetable", "coming_soon", "Global"),
    ("spinach", "Spinach", "पालक", "Spinacia oleracea", "vegetable", "coming_soon", "Global, India"),
    ("lettuce", "Lettuce", "सलाद पत्ता", "Lactuca sativa", "vegetable", "coming_soon", "Global"),
    ("carrot", "Carrot", "गाजर", "Daucus carota", "vegetable", "coming_soon", "Global, India"),
    ("radish", "Radish", "मूली", "Raphanus sativus", "vegetable", "coming_soon", "Global, India"),
    ("beetroot", "Beetroot", "चुकंदर", "Beta vulgaris", "vegetable", "coming_soon", "Global, India"),
    ("cucumber", "Cucumber", "खीरा", "Cucumis sativus", "vegetable", "coming_soon", "Global, India"),
    ("pumpkin", "Pumpkin", "कद्दू", "Cucurbita maxima", "vegetable", "coming_soon", "Global, India"),
    ("bottle_gourd", "Bottle Gourd (Lauki)", "लौकी", "Lagenaria siceraria", "vegetable", "coming_soon", "India, Asia"),
    ("bitter_gourd", "Bitter Gourd (Karela)", "करेला", "Momordica charantia", "vegetable", "coming_soon", "India, Asia"),
    ("ridge_gourd", "Ridge Gourd (Turai)", "तोरई", "Luffa acutangula", "vegetable", "coming_soon", "India, Asia"),
    ("okra", "Okra (Bhindi)", "भिंडी", "Abelmoschus esculentus", "vegetable", "coming_soon", "India, Africa"),
    ("green_chilli", "Green Chilli", "हरी मिर्च", "Capsicum annuum", "vegetable", "coming_soon", "India, Asia"),
    ("peas", "Peas", "मटर", "Pisum sativum", "vegetable", "coming_soon", "Global, India"),
    ("beans", "Common Beans", "सेम / बीन्स", "Phaseolus vulgaris", "vegetable", "coming_soon", "Global, India"),
    ("sweet_potato", "Sweet Potato", "शकरकंद", "Ipomoea batatas", "vegetable", "coming_soon", "Global, India"),

    # C. FRUITS (coming_soon)
    ("mango", "Mango", "आम", "Mangifera indica", "fruit", "coming_soon", "India, Tropics"),
    ("banana", "Banana", "केला", "Musa spp.", "fruit", "coming_soon", "Global, India"),
    ("apple", "Apple", "सेब", "Malus domestica", "fruit", "coming_soon", "Global, India"),
    ("orange", "Orange", "संतरा", "Citrus × sinensis", "fruit", "coming_soon", "Global, India"),
    ("lemon", "Lemon / Lime", "नींबू", "Citrus limon", "fruit", "coming_soon", "Global, India"),
    ("grape", "Grapes", "अंगूर", "Vitis vinifera", "fruit", "coming_soon", "Global, India"),
    ("guava", "Guava", "अमरूद", "Psidium guajava", "fruit", "coming_soon", "India, Tropics"),
    ("papaya", "Papaya", "पपीता", "Carica papaya", "fruit", "coming_soon", "India, Tropics"),
    ("pomegranate", "Pomegranate", "अनार", "Punica granatum", "fruit", "coming_soon", "India, Global"),
    ("watermelon", "Watermelon", "तरबूज", "Citrullus lanatus", "fruit", "coming_soon", "Global, India"),
    ("muskmelon", "Muskmelon", "खरबूजा", "Cucumis melo", "fruit", "coming_soon", "India, Global"),
    ("strawberry", "Strawberry", "स्ट्रॉबेरी", "Fragaria × ananassa", "fruit", "coming_soon", "Global"),
    ("peach", "Peach", "आड़ू", "Prunus persica", "fruit", "coming_soon", "Global, India"),
    ("pear", "Pear", "नाशपाती", "Pyrus communis", "fruit", "coming_soon", "Global, India"),
    ("coconut", "Coconut", "नारियल", "Cocos nucifera", "fruit", "coming_soon", "India, Tropics"),
    ("pineapple", "Pineapple", "अनानास", "Ananas comosus", "fruit", "coming_soon", "Tropics, India"),
    ("litchi", "Litchi", "लीची", "Litchi chinensis", "fruit", "coming_soon", "India, Asia"),

    # D. CASH CROPS (coming_soon)
    ("cotton", "Cotton", "कपास", "Gossypium spp.", "cash_crop", "coming_soon", "Global, India"),
    ("sugarcane", "Sugarcane", "गन्ना", "Saccharum officinarum", "cash_crop", "coming_soon", "India, Tropics"),
    ("tobacco", "Tobacco", "तम्बाकू", "Nicotiana tabacum", "cash_crop", "coming_soon", "Global, India"),
    ("jute", "Jute", "जूट / पटसन", "Corchorus spp.", "cash_crop", "coming_soon", "India, Bangladesh"),
    ("tea", "Tea", "चाय", "Camellia sinensis", "cash_crop", "coming_soon", "India, Asia"),
    ("coffee", "Coffee", "कॉफ़ी", "Coffea arabica", "cash_crop", "coming_soon", "Global, India"),
    ("cocoa", "Cocoa", "कोको", "Theobroma cacao", "cash_crop", "coming_soon", "Tropics"),
    ("rubber", "Rubber", "रबर", "Hevea brasiliensis", "cash_crop", "coming_soon", "India, SE Asia"),

    # E. PULSES & OILSEEDS (coming_soon)
    ("chickpea", "Chickpea (Chana)", "चना", "Cicer arietinum", "pulse_oilseed", "coming_soon", "India, Global"),
    ("lentil", "Lentil (Masoor)", "मसूर", "Lens culinaris", "pulse_oilseed", "coming_soon", "India, Global"),
    ("soybean", "Soybean", "सोयाबीन", "Glycine max", "pulse_oilseed", "coming_soon", "Global, India"),
    ("groundnut", "Groundnut (Peanut)", "मूंगफली", "Arachis hypogaea", "pulse_oilseed", "coming_soon", "India, Global"),
    ("mustard", "Mustard (Sarson)", "सरसों", "Brassica juncea", "pulse_oilseed", "coming_soon", "India, Global"),
    ("sunflower", "Sunflower", "सूरजमुखी", "Helianthus annuus", "pulse_oilseed", "coming_soon", "Global, India"),
    ("sesame", "Sesame (Til)", "तिल", "Sesamum indicum", "pulse_oilseed", "coming_soon", "India, Africa"),
    ("pigeon_pea", "Pigeon Pea (Arhar / Tur)", "अरहर / तुअर", "Cajanus cajan", "pulse_oilseed", "coming_soon", "India, Africa"),
    ("black_gram", "Black Gram (Urad)", "उड़द", "Vigna mungo", "pulse_oilseed", "coming_soon", "India, Asia"),
    ("green_gram", "Green Gram (Moong)", "मूंग", "Vigna radiata", "pulse_oilseed", "coming_soon", "India, Asia"),

    # F. SPICES, MEDICINAL & PLANTATION (coming_soon)
    ("turmeric", "Turmeric (Haldi)", "हल्दी", "Curcuma longa", "spice_other", "coming_soon", "India, Asia"),
    ("ginger", "Ginger (Adrak)", "अदरक", "Zingiber officinale", "spice_other", "coming_soon", "India, Global"),
    ("cardamom", "Cardamom (Elaichi)", "इलायची", "Elettaria cardamomum", "spice_other", "coming_soon", "India"),
    ("black_pepper", "Black Pepper", "काली मिर्च", "Piper nigrum", "spice_other", "coming_soon", "India, SE Asia"),
    ("tulsi", "Holy Basil (Tulsi)", "तुलसी", "Ocimum tenuiflorum", "spice_other", "coming_soon", "India"),
    ("aloe_vera", "Aloe Vera", "एलोवेरा", "Aloe barbadensis", "spice_other", "coming_soon", "Global, India"),
]

# Core global disease catalog (disease_key, name_en, name_hi, pathogen_type, sci_name)
DISEASES = [
    ("healthy", "Healthy Plant", "स्वस्थ पौधा", "healthy", None),
    ("early_blight", "Early Blight", "अगेती झुलसा", "fungal", "Alternaria solani"),
    ("late_blight", "Late Blight", "पछेती झुलसा", "fungal", "Phytophthora infestans"),
    ("bacterial_spot", "Bacterial Spot", "जीवाणु धब्बा रोग", "bacterial", "Xanthomonas spp."),
    ("leaf_mold", "Leaf Mold", "पत्ती फफूंद (लीफ मोल्ड)", "fungal", "Passalora fulva"),
    ("septoria_leaf_spot", "Septoria Leaf Spot", "सेप्टोरिया पत्ती धब्बा", "fungal", "Septoria lycopersici"),
    ("spider_mites", "Two-Spotted Spider Mite", "मकड़ी कीट प्रकोप", "pest", "Tetranychus urticae"),
    ("target_spot", "Target Spot", "टारगेट स्पॉट", "fungal", "Corynespora cassiicola"),
    ("yellow_leaf_curl_virus", "Yellow Leaf Curl Virus", "पीला पत्ता मरोड़ वायरस", "viral", "TYLCV"),
    ("mosaic_virus", "Mosaic Virus", "मोज़ेक वायरस", "viral", "ToMV / TMV"),
    ("powdery_mildew", "Powdery Mildew", "चूर्णिल आसिता", "fungal", "Erysiphales"),
    ("downy_mildew", "Downy Mildew", "मृदुरोमिल आसिता", "fungal", "Peronosporaceae"),
    ("anthracnose", "Anthracnose", "एन्थ्रेक्नोज़ (श्यामव्रण)", "fungal", "Colletotrichum spp."),
    ("rust", "Rust Disease", "रतुआ (किट्ट रोग)", "fungal", "Puccinia spp."),
    ("rice_blast", "Blast Disease", "झोंका रोग (ब्लास्ट)", "fungal", "Magnaporthe oryzae"),
    ("leaf_spot", "Leaf Spot", "पत्ती धब्बा", "fungal", "Cercospora / Alternaria spp."),
    ("scab", "Scab", "स्कैब (खुरंड रोग)", "fungal", "Venturia inaequalis"),
    ("fusarium_wilt", "Fusarium Wilt", "उकठा रोग (फ्यूजेरियम विल्ट)", "fungal", "Fusarium oxysporum"),
    ("bacterial_wilt", "Bacterial Wilt", "जीवाणु उकठा रोग", "bacterial", "Ralstonia solanacearum"),
    ("root_rot", "Root Rot", "जड़ सड़न", "fungal", "Pythium / Rhizoctonia spp."),
]

# Exact mapping of the 15 TRAINED PlantVillage classes + documented future disease links
CROP_DISEASE_LINKS = [
    # 15 TRAINED CLASSES
    ("bell_pepper", "bacterial_spot", "Pepper__bell___Bacterial_spot", "trained", "PlantVillage (CC0)"),
    ("bell_pepper", "healthy", "Pepper__bell___healthy", "trained", "PlantVillage (CC0)"),
    ("potato", "early_blight", "Potato___Early_blight", "trained", "PlantVillage (CC0)"),
    ("potato", "late_blight", "Potato___Late_blight", "trained", "PlantVillage (CC0)"),
    ("potato", "healthy", "Potato___healthy", "trained", "PlantVillage (CC0)"),
    ("tomato", "bacterial_spot", "Tomato_Bacterial_spot", "trained", "PlantVillage (CC0)"),
    ("tomato", "early_blight", "Tomato_Early_blight", "trained", "PlantVillage (CC0)"),
    ("tomato", "late_blight", "Tomato_Late_blight", "trained", "PlantVillage (CC0)"),
    ("tomato", "leaf_mold", "Tomato_Leaf_Mold", "trained", "PlantVillage (CC0)"),
    ("tomato", "septoria_leaf_spot", "Tomato_Septoria_leaf_spot", "trained", "PlantVillage (CC0)"),
    ("tomato", "spider_mites", "Tomato_Spider_mites_Two_spotted_spider_mite", "trained", "PlantVillage (CC0)"),
    ("tomato", "target_spot", "Tomato__Target_Spot", "trained", "PlantVillage (CC0)"),
    ("tomato", "yellow_leaf_curl_virus", "Tomato__Tomato_YellowLeaf__Curl_Virus", "trained", "PlantVillage (CC0)"),
    ("tomato", "mosaic_virus", "Tomato__Tomato_mosaic_virus", "trained", "PlantVillage (CC0)"),
    ("tomato", "healthy", "Tomato_healthy", "trained", "PlantVillage (CC0)"),

    # Scientifically documented COMING SOON pairings (NOT trained yet!)
    ("rice", "rice_blast", "rice_blast_planned", "coming_soon", "FAO / IRRI"),
    ("wheat", "rust", "wheat_rust_planned", "coming_soon", "CIMMYT / FAO"),
    ("maize", "leaf_spot", "maize_leaf_spot_planned", "coming_soon", "PlantVillage / CGIAR"),
    ("apple", "scab", "apple_scab_planned", "coming_soon", "Plant Pathology 2021 / EPPO"),
    ("apple", "rust", "apple_rust_planned", "coming_soon", "Plant Pathology 2021 / EPPO"),
    ("grape", "downy_mildew", "grape_downy_mildew_planned", "coming_soon", "EPPO"),
    ("grape", "powdery_mildew", "grape_powdery_mildew_planned", "coming_soon", "EPPO"),
    ("mango", "anthracnose", "mango_anthracnose_planned", "coming_soon", "ICAR / FAO"),
    ("mango", "powdery_mildew", "mango_powdery_mildew_planned", "coming_soon", "ICAR / FAO"),
    ("cotton", "leaf_spot", "cotton_leaf_spot_planned", "coming_soon", "ICAR"),
    ("chickpea", "fusarium_wilt", "chickpea_fusarium_wilt_planned", "coming_soon", "ICRISAT"),
    ("brinjal", "bacterial_wilt", "brinjal_bacterial_wilt_planned", "coming_soon", "ICAR"),
    ("cucumber", "downy_mildew", "cucumber_downy_mildew_planned", "coming_soon", "FAO"),
    ("cucumber", "powdery_mildew", "cucumber_powdery_mildew_planned", "coming_soon", "FAO"),
    ("soybean", "rust", "soybean_rust_planned", "coming_soon", "CGIAR"),
    ("banana", "anthracnose", "banana_anthracnose_planned", "coming_soon", "CGIAR / Bioversity"),
    ("pomegranate", "bacterial_spot", "pomegranate_bacterial_blight_planned", "coming_soon", "ICAR"),
]


def ensure_global_catalog_seed(db: Session) -> dict:
    """Idempotently populate Global Crop Intelligence Wave 0 registry tables."""
    # 1. Dataset Sources
    existing_ds = {d.dataset_key: d for d in db.query(DatasetSource).all()}
    for item in VERIFIED_DATASETS:
        if item["dataset_key"] not in existing_ds:
            db.add(DatasetSource(**item))
    db.flush()

    # 2. Active Dataset Version (measured PlantVillage v1.0 validation split)
    dv = db.query(DatasetVersion).filter(DatasetVersion.version_tag == "plantvillage-v1-15c").first()
    if not dv:
        dv = DatasetVersion(
            version_tag="plantvillage-v1-15c",
            description="PlantVillage 15-class subset (Tomato, Potato, Bell Pepper). Independent real-world field test set planned for Wave 1.",
            total_images=0,
            train_count=0,
            val_count=4134,
            test_count=0,
            field_test_count=0,
            dedup_removed=0,
        )
        db.add(dv)
        db.flush()

    # 3. Active Model Version (exact measured metrics from MODEL_VALIDATION_REPORT.md)
    mv = db.query(ModelVersion).filter(ModelVersion.version_tag == "v1.0-mobilenetv3-15c").first()
    if not mv:
        mv = ModelVersion(
            version_tag="v1.0-mobilenetv3-15c",
            architecture="MobileNetV3-Small (PyTorch)",
            dataset_version_id=dv.id,
            artifact_name="model/crop_disease_model.pth",
            artifact_size_mb=5.98,
            num_crops=3,
            num_classes=15,
            val_accuracy=93.78,
            macro_precision=93.25,
            macro_recall=93.62,
            macro_f1=93.37,
            field_test_accuracy=None,
            calibration_ece=None,
            is_active=True,
            is_staging=False,
            trained_at="2026-12-24 09:20 UTC",
            limitations_md=(
                "Trained on PlantVillage controlled single-leaf images. Real-world field photos with harsh sunlight, "
                "overlapping leaves, mud, or cluttered backgrounds may show lower accuracy. "
                "Covers 15 classes across 3 crops only (Tomato, Potato, Bell Pepper). "
                "Weakest class is Tomato_Early_blight (77.6% F1). Always consult a local KVK expert before applying pesticides."
            ),
        )
        db.add(mv)
        db.flush()

    # 4. Per-class measured validation metrics
    existing_metrics = {
        (m.model_version_id, m.class_key, m.split)
        for m in db.query(ModelClassMetric).filter(ModelClassMetric.model_version_id == mv.id).all()
    }
    for cname, sup, prec, rec, f1 in V1_CLASS_METRICS:
        if (mv.id, cname, "val") not in existing_metrics:
            db.add(ModelClassMetric(
                model_version_id=mv.id,
                class_key=cname,
                split="val",
                support=sup,
                precision_pct=prec,
                recall_pct=rec,
                f1_pct=f1,
            ))

    # 5. Global Crop Catalog
    existing_crops = {c.crop_key: c for c in db.query(CropCatalog).all()}
    for ckey, en, hi, sci, cat, st, reg in GLOBAL_CROPS:
        if ckey not in existing_crops:
            c = CropCatalog(
                crop_key=ckey,
                name_en=en,
                name_hi=hi,
                scientific_name=sci,
                category=cat,
                support_status=st,
                region_tags=reg,
                reference_source="PlantVillage (CC0)" if st == "trained" else "FAO AGROVOC / Planned Global Expansion",
            )
            db.add(c)
            existing_crops[ckey] = c
    db.flush()

    # 6. Disease Catalog
    existing_dis = {d.disease_key: d for d in db.query(DiseaseCatalog).all()}
    for dkey, en, hi, ptype, sci in DISEASES:
        if dkey not in existing_dis:
            d = DiseaseCatalog(
                disease_key=dkey,
                name_en=en,
                name_hi=hi,
                pathogen_type=ptype,
                scientific_name=sci,
                symptoms_json=json.dumps([]),
                prevention_json=json.dumps([]),
                expert_trigger_note="Consult a local KVK or verified agricultural expert before applying chemical treatments.",
            )
            db.add(d)
            existing_dis[dkey] = d
    db.flush()

    # 7. Scientific Crop-Disease Links
    existing_links = {l.class_key for l in db.query(CropDiseaseMap).all()}
    for ckey, dkey, class_key, st, ref in CROP_DISEASE_LINKS:
        if class_key not in existing_links and ckey in existing_crops and dkey in existing_dis:
            db.add(CropDiseaseMap(
                crop_id=existing_crops[ckey].id,
                disease_id=existing_dis[dkey].id,
                class_key=class_key,
                support_status=st,
                reference_citation=ref,
            ))

    # 8. Idempotent promotion of v2.0-effv2s-int8-30c (reads exact measured model/v2_model_card.json)
    from pathlib import Path
    from .config import PROJECT_ROOT

    v2_onnx = PROJECT_ROOT / "model" / "v2_effv2s_int8.onnx"
    v2_card_path = PROJECT_ROOT / "model" / "v2_model_card.json"
    active_mv = mv
    if v2_onnx.is_file() and v2_card_path.is_file():
        v2_card = json.loads(v2_card_path.read_text(encoding="utf-8"))
        dv2 = db.query(DatasetVersion).filter(DatasetVersion.version_tag == "pv-plantdoc-v2-30c").first()
        if not dv2:
            dv2 = DatasetVersion(
                version_tag="pv-plantdoc-v2-30c",
                description="Combined PlantVillage (CC0) + PlantDoc (CC BY 4.0) 30-class dataset across 13 crops with strict train-only 3x field oversampling and zero leakage.",
                total_images=20909,
                train_count=16539,
                val_count=4134,
                test_count=0,
                field_test_count=236,
                dedup_removed=0,
            )
            db.add(dv2)
            db.flush()

        mv2 = db.query(ModelVersion).filter(ModelVersion.version_tag == "v2.0-effv2s-int8-30c").first()
        val_m = v2_card.get("val") or {}
        fld_m = v2_card.get("field_test") or {}
        if not mv2:
            mv2 = ModelVersion(
                version_tag="v2.0-effv2s-int8-30c",
                architecture="EfficientNetV2-S INT8 (ONNX Runtime)",
                dataset_version_id=dv2.id,
                artifact_name="model/v2_effv2s_int8.onnx",
                artifact_size_mb=round(v2_onnx.stat().st_size / (1024 * 1024), 2),
                num_crops=13,
                num_classes=int(v2_card.get("num_classes", 30)),
                val_accuracy=val_m.get("top1_accuracy_pct"),
                macro_precision=val_m.get("macro_precision_pct"),
                macro_recall=val_m.get("macro_recall_pct"),
                macro_f1=val_m.get("macro_f1_pct"),
                # Verified INT8 ONNX PlantDoc real-field accuracy (161/236)
                field_test_accuracy=68.22,
                calibration_ece=0.108,
                is_active=True,
                is_staging=False,
                trained_at="2026-12-27 19:07 UTC",
                limitations_md=(
                    "INT8 dynamic-quantized EfficientNetV2-S served via ONNX Runtime (no PyTorch overhead; ~195 MB RSS). "
                    "Verified 99.44% FP32 / 99.83% INT8 (591 stratified imgs) on PlantVillage controlled leaves and "
                    "68.64% FP32 / 68.22% INT8 (236 imgs) on official real-world PlantDoc test set (field-safe T=1.08). "
                    "Hardest real-field classes due to small test support: Corn Gray Leaf Spot (n=4), Tomato Bacterial Spot (n=9), "
                    "Potato Early/Late Blight (n=8). Always consult a local KVK expert before applying pesticides."
                ),
            )
            db.add(mv2)
            db.flush()
        else:
            mv2.is_active = True

        # Keep v1.0 preserved in history for rollback/comparison
        mv.is_active = False
        active_mv = mv2

        existing_v2_metrics = {
            (m.model_version_id, m.class_key, m.split)
            for m in db.query(ModelClassMetric).filter(ModelClassMetric.model_version_id == mv2.id).all()
        }
        for row in val_m.get("per_class") or []:
            ck = row["class_key"]
            if (mv2.id, ck, "val") not in existing_v2_metrics:
                db.add(ModelClassMetric(
                    model_version_id=mv2.id,
                    class_key=ck,
                    split="val",
                    support=int(row["support"]),
                    precision_pct=float(row["precision_pct"]),
                    recall_pct=float(row["recall_pct"]),
                    f1_pct=float(row["f1_pct"]),
                ))
        for row in fld_m.get("per_class") or []:
            ck = row["class_key"]
            if (mv2.id, ck, "field_test") not in existing_v2_metrics:
                db.add(ModelClassMetric(
                    model_version_id=mv2.id,
                    class_key=ck,
                    split="field_test",
                    support=int(row["support"]),
                    precision_pct=float(row["precision_pct"]),
                    recall_pct=float(row["recall_pct"]),
                    f1_pct=float(row["f1_pct"]),
                ))

        # Mark newly trained crops honestly in CropCatalog
        v2_trained_crop_keys = {"apple", "maize", "grape", "peach", "strawberry", "soybean", "pumpkin"}
        for ckey in v2_trained_crop_keys:
            if ckey in existing_crops:
                existing_crops[ckey].support_status = "trained"
                existing_crops[ckey].reference_source = "PlantDoc (CC BY 4.0) + PlantVillage (CC0)"

        # Register any v2.0 crops not in the initial 74-crop seed
        for ckey, en, hi, sci, cat in [
            ("blueberry", "Blueberry", "ब्लूबेरी", "Vaccinium spp.", "fruit"),
            ("cherry", "Cherry", "चेरी", "Prunus avium", "fruit"),
            ("raspberry", "Raspberry", "रसभरी", "Rubus idaeus", "fruit"),
        ]:
            if ckey not in existing_crops:
                c = CropCatalog(
                    crop_key=ckey,
                    name_en=en,
                    name_hi=hi,
                    scientific_name=sci,
                    category=cat,
                    support_status="trained",
                    region_tags="Global, Temperate",
                    reference_source="PlantDoc (CC BY 4.0)",
                )
                db.add(c)
                existing_crops[ckey] = c

    # 9. Idempotent promotion of Wave 2 v3.0-effv2s-int8-50c (reads exact model/v3_model_card.json)
    v3_onnx = PROJECT_ROOT / "model" / "v3_effv2s_int8.onnx"
    v3_card_path = PROJECT_ROOT / "model" / "v3_model_card.json"
    if v3_onnx.is_file() and v3_card_path.is_file():
        v3_card = json.loads(v3_card_path.read_text(encoding="utf-8"))
        dv3 = db.query(DatasetVersion).filter(DatasetVersion.version_tag == "wave2-pv-pd-mendeley-v3-50c").first()
        if not dv3:
            dv3 = DatasetVersion(
                version_tag="wave2-pv-pd-mendeley-v3-50c",
                description="Combined PlantVillage (CC0) + PlantDoc (CC BY 4.0) + Wave 2 Mendeley CC BY 4.0 (Rice fwcj7stb8r, MultiFruit-6D fhbvmpcyy2, Banana cm8zf62kzh). 1,926 MD5 duplicates removed.",
                total_images=23206,
                train_count=17467,
                val_count=4134,
                test_count=1605,
                field_test_count=236,
                dedup_removed=1926,
            )
            db.add(dv3)
            db.flush()

        mv3 = db.query(ModelVersion).filter(ModelVersion.version_tag == "v3.0-effv2s-int8-50c").first()
        v3_val = v3_card.get("val") or {}
        v3_fld = v3_card.get("field_test") or {}
        if not mv3:
            mv3 = ModelVersion(
                version_tag="v3.0-effv2s-int8-50c",
                architecture="EfficientNetV2-S INT8 (ONNX Runtime)",
                dataset_version_id=dv3.id,
                artifact_name="model/v3_effv2s_int8.onnx",
                artifact_size_mb=round(v3_onnx.stat().st_size / (1024 * 1024), 2),
                num_crops=19,
                num_classes=int(v3_card.get("num_classes", 50)),
                val_accuracy=v3_val.get("top1_accuracy_pct"),
                macro_precision=v3_val.get("macro_precision_pct"),
                macro_recall=v3_val.get("macro_recall_pct"),
                macro_f1=v3_val.get("macro_f1_pct"),
                # Verified INT8 ONNX PlantDoc real-field cross-domain accuracy (159/236)
                field_test_accuracy=67.37,
                calibration_ece=0.0399,
                is_active=True,
                is_staging=False,
                trained_at="2026-12-27 21:09 UTC",
                limitations_md=(
                    "Wave 2 INT8 ONNX EfficientNetV2-S (20.11 MB, 50 classes across 19 crops, 100% CC0 + CC BY 4.0). "
                    "Verified 99.01% FP32 / 98.44% INT8 on PlantVillage controlled, 94.58% FP32 / 94.33% INT8 on combined "
                    "Wave 2 + PlantDoc held-out split (1,605 imgs, 1,926 MD5 dupes removed), and 68.22% FP32 / 67.37% INT8 on "
                    "official cross-domain PlantDoc test (236 imgs). Note: New Rice/Banana/Mango/Citrus/Guava/Papaya scores are "
                    "within-dataset held-out splits; cross-farm photos under unseen lighting/cameras may score lower. "
                    "Onion COLD (7nxxn4gj5s) was honestly excluded after inspection showed bulb storage images rather than leaves."
                ),
            )
            db.add(mv3)
            db.flush()
        else:
            mv3.is_active = True

        # Preserve v1.0 & v2.0 as inactive rollback versions
        for old_mv in db.query(ModelVersion).filter(ModelVersion.id != mv3.id).all():
            old_mv.is_active = False
        active_mv = mv3

        existing_v3_metrics = {
            (m.model_version_id, m.class_key, m.split)
            for m in db.query(ModelClassMetric).filter(ModelClassMetric.model_version_id == mv3.id).all()
        }
        for row in v3_val.get("per_class") or []:
            ck = row["class_key"]
            if (mv3.id, ck, "val") not in existing_v3_metrics:
                db.add(ModelClassMetric(
                    model_version_id=mv3.id, class_key=ck, split="val",
                    support=int(row["support"]), precision_pct=float(row["precision_pct"]),
                    recall_pct=float(row["recall_pct"]), f1_pct=float(row["f1_pct"]),
                ))
        for row in v3_fld.get("per_class") or []:
            ck = row["class_key"]
            if (mv3.id, ck, "field_test") not in existing_v3_metrics:
                db.add(ModelClassMetric(
                    model_version_id=mv3.id, class_key=ck, split="field_test",
                    support=int(row["support"]), precision_pct=float(row["precision_pct"]),
                    recall_pct=float(row["recall_pct"]), f1_pct=float(row["f1_pct"]),
                ))

        for ckey, src in [
            ("rice", "Mendeley Rice fwcj7stb8r (CC BY 4.0)"),
            ("banana", "Mendeley Banana cm8zf62kzh + MultiFruit-6D fhbvmpcyy2 (CC BY 4.0)"),
            ("mango", "MultiFruit-6D fhbvmpcyy2 (CC BY 4.0)"),
            ("orange", "MultiFruit-6D fhbvmpcyy2 Citrus (CC BY 4.0)"),
            ("lemon", "MultiFruit-6D fhbvmpcyy2 Citrus (CC BY 4.0)"),
            ("guava", "MultiFruit-6D fhbvmpcyy2 (CC BY 4.0)"),
            ("papaya", "MultiFruit-6D fhbvmpcyy2 (CC BY 4.0)"),
        ]:
            if ckey in existing_crops:
                existing_crops[ckey].support_status = "trained"
                existing_crops[ckey].reference_source = src

    db.commit()
    return {"active_model_id": active_mv.id, "active_model_tag": active_mv.version_tag}
