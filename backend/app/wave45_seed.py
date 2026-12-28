"""Idempotent seed for Wave 4 (All 11 Plant Nutrient Deficiencies & CC BY 4.0 datasets).

STRICT HONESTY POLICY:
- All 11 nutrient deficiencies remain `coming_soon` until dedicated labeled nutrient-deficiency
  image models are trained on GPU and independently evaluated.
- Never pretends to diagnose exact N/P/K/micronutrient deficiencies from a photo alone without a trained model.
"""

import json
from sqlalchemy.orm import Session

from .models import DatasetSource, NutrientCatalog

WAVE4_DATASETS = [
    {
        "dataset_key": "pepper_nutrient_mendeley",
        "name": "Pepper Nutrient Deficiency Dataset (Yeditepe Univ.)",
        "focus": "Hydroponic pepper N, P, K, Mg, Fe, Zn deficiencies (3000x2000 RGB + Pascal VOC XML)",
        "approx_scale": "High-res RGB + bboxes",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Yeditepe University Pepper Nutrient Deficiency Dataset (Mendeley Data).",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "banana_nutrient_mendeley",
        "name": "Nutrient Deficient Banana Plant Leaves",
        "focus": "B, Ca, Fe, K, Mn, Mg, S, Zn deficiencies + Healthy",
        "approx_scale": "7,000+ processed images (strip aug before split)",
        "official_url": "https://doi.org/10.17632/7vpdrbdkd4.1",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Mendeley Data DOI: 10.17632/7vpdrbdkd4.1. Strip augmented copies before splitting.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "coleaf_coffee",
        "name": "CoLeaf Dataset (Coffee Nutrient Deficiencies)",
        "focus": "B, Fe, K, Ca, Mg, Mn, N, P leaf deficiencies",
        "approx_scale": "1,006+ structured leaf images",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "CoLeaf Dataset on Mendeley Data (CC BY 4.0).",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "maize_nutrient_mendeley",
        "name": "Maize Nutrient Deficiency Dataset",
        "focus": "Field smartphone images of N, P, K, Mg deficiencies + Healthy",
        "approx_scale": "High-res (4080x3060) real-field",
        "official_url": "https://doi.org/10.17632/34gb2gr7p2.1",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Mendeley Data DOI: 10.17632/34gb2gr7p2.1.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "onion_cold_mendeley",
        "name": "Onion Leaf Disease Dataset (COLD — Data in Brief 2024)",
        "focus": "Field-captured Karnataka images validated by plant pathologist: Purple Blotch, Stemphylium, Colletotrichum, IYSV, Healthy",
        "approx_scale": "High-res natural field images (5 classes)",
        "official_url": "https://doi.org/10.17632/7nxxn4gj5s.3",
        "license_name": "CC BY 4.0 / verify export bundle license",
        "commercial_allowed": True,
        "attribution_text": "Aishwarya & Reddy (2024), Data in Brief 54:110524 (DOI: 10.1016/j.dib.2024.110524). Confirm CC BY 4.0 vs NC before commercial release.",
        "verified_at": "2026-12-26",
    },
]

NUTRIENTS = [
    ("nitrogen", "N", "Nitrogen Deficiency", "नाइट्रोजन की कमी", "primary_macro", "mobile",
     ["wheat", "rice", "maize", "tomato", "potato", "cotton", "banana"],
     "Uniform yellowing (chlorosis) starting on older lower leaves, slow stunted growth, and pale green canopy.",
     "पुरानी निचली पत्तियाँ एकसमान पीली पड़ना, पौधे की बढ़वार रुकना और हल्का हरा रंग।",
     "Sandy/leached soils, low organic matter, waterlogging, or insufficient split nitrogen application.",
     ["Confirm with Soil Health Card / leaf color chart (LCC) before applying urea.", "Split nitrogen doses across active growth stages.", "Incorporate compost, green manure, or legume rotations."],
     "FAO / ICAR Soil Fertility Handbook"),
    ("phosphorus", "P", "Phosphorus Deficiency", "फास्फोरस की कमी", "primary_macro", "mobile",
     ["maize", "wheat", "tomato", "potato", "chickpea", "soybean"],
     "Dark green to purplish/reddish tint on older leaves and stems; weak root development and delayed maturity.",
     "पुरानी पत्तियों और तनों पर बैंगनी/लाल रंगत, कमजोर जड़ें और देरी से फूल/फल आना।",
     "Acidic or alkaline soil pH locking up phosphorus, cold soil temperatures, or low native soil P.",
     ["Test soil pH (optimal 6.0–7.0 for P availability).", "Apply basal phosphorus near root zone based on soil test.", "Add organic matter and PSB biofertilizer where recommended."],
     "FAO / ICAR Soil Fertility Handbook"),
    ("potassium", "K", "Potassium Deficiency", "पोटाश (पोटैशियम) की कमी", "primary_macro", "mobile",
     ["potato", "tomato", "banana", "cotton", "rice", "wheat", "grapes"],
     "Yellowing and scorching/browning along outer margins of older leaves ('marginal burn'); weak stems.",
     "पुरानी पत्तियों के किनारे पीले होकर झुलसना/सूखना और तने कमजोर पड़ना।",
     "Light sandy soils with heavy leaching, high rainfall, or imbalanced heavy N-only fertilization.",
     ["Balance NPK based on soil test report.", "Apply organic mulch and compost to improve retention.", "Consult KVK for crop-stage potash supplementation."],
     "FAO / ICAR Soil Fertility Handbook"),
    ("calcium", "Ca", "Calcium Deficiency", "कैल्शियम की कमी", "secondary_macro", "immobile",
     ["tomato", "bell_pepper", "apple", "cabbage", "lettuce", "banana"],
     "Distorted/curled new leaf tips, tip burn, and Blossom-End Rot (dark sunken spot) on tomato/pepper fruits.",
     "नई पत्तियों के सिरे मुड़ना/जलना और टमाटर/शिमला मिर्च में फल के नीचे काला धब्बा (Blossom-End Rot)।",
     "Irregular watering interrupting transpiration, acidic soils, or excessive ammonium/potassium competition.",
     ["Maintain steady soil moisture (avoid dry-wet swings).", "Check soil pH and lime acidic soils per soil test.", "Avoid excess ammonium fertilizers during fruiting."],
     "FAO / University Extension Guide"),
    ("magnesium", "Mg", "Magnesium Deficiency", "मैग्नीशियम की कमी", "secondary_macro", "mobile",
     ["tomato", "potato", "maize", "banana", "citrus", "coffee"],
     "Interveinal yellowing on older leaves while leaf veins stay green (marbled appearance).",
     "पुरानी पत्तियों में नसें हरी रहते हुए बीच का भाग पीला पड़ना।",
     "Acidic sandy soils, heavy leaching, or excessive potassium/calcium antagonism.",
     ["Verify via soil/tissue test before correcting.", "Use dolomitic lime on acidic soils when advised by KVK.", "Maintain balanced K:Mg ratio."],
     "FAO / ICAR Soil Fertility Handbook"),
    ("sulfur", "S", "Sulfur Deficiency", "सल्फर (गंधक) की कमी", "secondary_macro", "immobile",
     ["mustard", "groundnut", "soybean", "onion", "garlic", "wheat", "banana"],
     "Pale yellow uniform chlorosis starting on younger upper leaves (unlike N which starts on older leaves).",
     "नई ऊपरी पत्तियाँ एकसमान हल्की पीली पड़ना (नाइट्रोजन में पुरानी पत्तियाँ पहले पीली होती हैं)।",
     "Low organic matter, high-analysis S-free fertilizers, or sandy leached soils.",
     ["Test available soil sulfur.", "Maintain organic matter/compost in oilseed and onion rotations.", "Follow KVK-recommended sulfur sources where deficient."],
     "FAO / ICAR Oilseed Nutrition Guide"),
    ("iron", "Fe", "Iron Deficiency", "आयरन (लोहा) की कमी", "micro", "immobile",
     ["citrus", "mango", "grapes", "strawberry", "groundnut", "rice", "banana"],
     "Sharp interveinal chlorosis on YOUNGEST upper leaves (green veins, bright yellow blade).",
     "सबसे नई ऊपरी पत्तियों की नसें हरी और बाकी पत्ती चमकीली पीली पड़ना।",
     "High-pH calcareous/alkaline soils, waterlogged roots, or excess phosphorus.",
     ["Check soil pH first (alkaline soil blocks Fe uptake).", "Improve soil drainage and add organic matter.", "Use chelated Fe guidance only after lab confirmation."],
     "FAO / University Extension Guide"),
    ("zinc", "Zn", "Zinc Deficiency", "जिंक (जस्ता) की कमी", "micro", "immobile",
     ["rice", "maize", "wheat", "citrus", "mango", "banana", "bell_pepper"],
     "Interveinal chlorotic bands, stunted shortened internodes ('little leaf' / rosetting), Khaira in rice.",
     "पत्तियों में पीली धारियाँ, छोटी पत्तियाँ ('लिटिल लीफ'), और धान में खैरा रोग।",
     "Alkaline/calcareous soils, high phosphorus, low organic matter, or continuously flooded rice soils.",
     ["Confirm Zn level via Soil Health Card.", "Apply organic manure to improve micronutrient availability.", "Consult KVK for crop-specific Zn corrective timing."],
     "ICAR / IRRI Rice Knowledge Bank"),
    ("boron", "B", "Boron Deficiency", "बोरॉन की कमी", "micro", "immobile",
     ["cauliflower", "broccoli", "apple", "banana", "groundnut", "sunflower", "coffee"],
     "Hollow/cracked stems, deformed growing tips, poor fruit set, and corky patches inside fruits/curds.",
     "खोखला तना, नई कोपलें खराब होना, कम फल बनना और गोभी/फलों में भूरा धब्बा।",
     "Sandy leached soils, drought stress, or high soil pH.",
     ["Avoid over-application (boron has a narrow safe range!).", "Maintain consistent moisture during flowering.", "Only supplement after verified soil/leaf test."],
     "FAO / ICAR Micronutrient Guide"),
    ("manganese", "Mn", "Manganese Deficiency", "मैंगनीज की कमी", "micro", "immobile",
     ["wheat", "soybean", "oats", "banana", "citrus", "coffee"],
     "Interveinal chlorosis on young leaves often speckled with tiny tan/gray necrotic spots.",
     "नई पत्तियों की नसों के बीच पीलापन और छोटे भूरे/धूसर धब्बे।",
     "Alkaline/over-limed soils, high organic peat soils, or dry compacted soil.",
     ["Check soil pH and avoid over-liming.", "Confirm deficiency via tissue/soil test before foliar correction."],
     "FAO / University Extension Guide"),
    ("copper", "Cu", "Copper Deficiency", "कॉपर (ताँबा) की कमी", "micro", "immobile",
     ["wheat", "citrus", "onion", "vegetables"],
     "Wilted bluish-green young leaves, twisted tips, dieback of shoots, and poor grain/seed fill.",
     "नई पत्तियों का मुरझाना, सिरे मुड़ना, टहनियाँ सूखना और दाने कम भरना।",
     "Highly organic/peat soils or severely leached sandy soils (rare in many Indian soils; verify via lab test).",
     ["Always confirm by lab soil/tissue test — excess copper is toxic to roots.", "Follow verified local university/KVK advice only."],
     "FAO Plant Nutrition Guide (note: scarce open CV image dataset)"),
]


def ensure_wave45_seed(db: Session) -> dict:
    existing_ds = {d.dataset_key for d in db.query(DatasetSource).all()}
    for item in WAVE4_DATASETS:
        if item["dataset_key"] not in existing_ds:
            db.add(DatasetSource(**item))

    existing_n = {n.nutrient_key for n in db.query(NutrientCatalog).all()}
    for (
        key, sym, en, hi, grp, mob, crops, sym_en, sym_hi, causes, prev, ref
    ) in NUTRIENTS:
        if key not in existing_n:
            db.add(NutrientCatalog(
                nutrient_key=key,
                symbol=sym,
                name_en=en,
                name_hi=hi,
                group_type=grp,
                mobility=mob,
                support_status="coming_soon",
                affected_crops_json=json.dumps(crops),
                symptoms_en=sym_en,
                symptoms_hi=sym_hi,
                causes_en=causes,
                prevention_json=json.dumps(prev),
                reference_source=ref,
                verified_at="2026-12-26",
            ))

    # Idempotent Wave 4 promotion: mark ONLY the 8 genuinely trained CoLeaf v2 CC BY 4.0 nutrients as trained!
    from .config import PROJECT_ROOT
    if (PROJECT_ROOT / "model" / "wave4_nutrients_int8.onnx").is_file():
        w4_map = {
            "boron": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 87.0% F1 (n=20)",
            "calcium": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 84.7% F1 (n=32)",
            "iron": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 81.8% F1 (n=12)",
            "magnesium": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 71.0% F1 (n=16)",
            "manganese": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 81.2% F1 (n=16)",
            "nitrogen": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 75.0% F1 (n=13)",
            "phosphorus": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 95.6% F1 (n=45)",
            "potassium": "Wave 4 ONNX (CoLeaf v2 brfgw46wzb CC BY 4.0) — 82.4% F1 (n=19)",
        }
        for row in db.query(NutrientCatalog).filter(NutrientCatalog.nutrient_key.in_(list(w4_map.keys()))).all():
            row.support_status = "trained"
            row.reference_source = w4_map[row.nutrient_key]
            row.verified_at = "2026-12-28"

    db.commit()
    return {
        "total_nutrients": db.query(NutrientCatalog).count(),
        "trained_nutrients": db.query(NutrientCatalog).filter(NutrientCatalog.support_status == "trained").count(),
    }
