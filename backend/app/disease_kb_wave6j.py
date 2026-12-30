"""Agronomic disease & healthy crop profiles for Wave 6J (Garlic, Tulsi, Barley — 9 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6J_CROP_NAMES: dict[str, dict[str, str]] = {
    "garlic": {"en": "Garlic (Lahsun)", "hi": "लहसुन", "es": "Ajo", "fr": "Ail", "ar": "ثوم"},
    "tulsi": {"en": "Holy Basil (Tulsi)", "hi": "तुलसी", "es": "Albahaca sagrada", "fr": "Basilic sacré", "ar": "تولسي"},
    "barley": {"en": "Barley (Jau)", "hi": "जौ", "es": "Cebada", "fr": "Orge", "ar": "شعير"},
}


def _healthy(crop_key: str, en: str, hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en} leaf appears healthy with no clear visible disease or pest lesions.",
            "hi": f"इस फोटो में आपकी {hi} की पत्ती स्वस्थ दिख रही है और किसी बीमारी या कीट के स्पष्ट लक्षण नहीं हैं।",
        },
        "symptoms": {"en": ["Uniform green foliage without major spots, yellowing, or blight."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
        "causes": {"en": ["Good field hygiene, balanced nutrition, and proper drainage."], "hi": ["अच्छी देखभाल, संतुलित पोषण और सही जल निकासी।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy foliage."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, drainage, and weed-free borders."], "hi": ["उचित दूरी, जल निकासी और खेत की सफाई बनाए रखें।"]},
        "precautions": {"en": ["Re-scan if spots, yellowing, or drying appear later."], "hi": ["आगे लक्षण दिखने पर दोबारा जांच करें।"]},
    }


def _dis(crop_key: str, cat: str, nen: str, nhi: str, sym_en: str, sym_hi: str, cause_en: str, cause_hi: str, org_en: str, org_hi: str, chem_en: str, chem_hi: str, prev_en: str, prev_hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": cat,
        "is_healthy": False,
        "summary": {"en": f"{nen} — possible symptom match.", "hi": f"{nhi} के संभावित लक्षण दिखे हैं।"},
        "symptoms": {"en": [sym_en], "hi": [sym_hi]},
        "causes": {"en": [cause_en], "hi": [cause_hi]},
        "organic_treatments": {"en": [org_en], "hi": [org_hi]},
        "chemical_treatments": {"en": [chem_en], "hi": [chem_hi]},
        "prevention": {"en": [prev_en], "hi": [prev_hi]},
        "precautions": {
            "en": ["Confirm with your local KVK or agriculture officer before spraying and follow approved product labels."],
            "hi": ["छिड़काव से पहले स्थानीय KVK या कृषि अधिकारी से पुष्टि करें और पैकेट लेबल का पालन करें।"],
        },
    }


_HEALTHY_SPECS = [
    ("Garlic___healthy", "garlic", "Garlic (Lahsun)", "लहसुन"),
    ("Tulsi___healthy", "tulsi", "Holy Basil (Tulsi)", "तुलसी"),
    ("Barley___healthy", "barley", "Barley (Jau)", "जौ"),
]

_SPECS: dict[str, tuple] = {
    "Garlic___Tipburn": ("garlic", "abiotic", "Tipburn / Leaf Tip Drying (Garlic)", "लहसुन में टिपबर्न (पत्ती की नोक सूखना)", "Yellowing and dry brown scorching starting at the tips of garlic leaves and moving downward.", "लहसुन की पत्तियों की नोक से पीलापन व भूरा सूखना।", "Moisture stress, high salinity/heat, calcium/nutrient imbalance, or early blight/thrips stress.", "पानी की कमी, लवणता/गर्मी, पोषण असंतुलन या शुरुआती थ्रिप्स/फफूंद तनाव।", "Maintain even irrigation and check soil moisture; avoid excessive nitrogen.", "नियमित संतुलित सिंचाई दें और अधिक यूरिया से बचें।", "Test soil and rule out thrips/Stemphylium blight with KVK before spraying.", "स्प्रे से पहले मिट्टी जांच व थ्रिप्स/ब्लाइट की पुष्टि KVK से करें।", "Mulch rows and avoid sudden drought-to-flood watering.", "मल्चिंग अपनाएँ व जल निकासी सही रखें।"),
    "Tulsi___Downy_mildew": ("tulsi", "fungal", "Downy Mildew (Tulsi)", "तुलसी का मृदुरोमिल आसिता (डाउनी मिल्ड्यू)", "Yellowing between leaf veins with grayish-purple fuzzy mold underneath leaves.", "पत्तियों पर नसों के बीच पीलापन और निचली सतह पर सलेटी-बैंगनी फफूंद।", "Peronospora fungus favored by cool humid shaded conditions.", "ठंडी व नम छायादार परिस्थितियों में फैलने वाला फफूंद।", "Remove infected leaves immediately, improve airflow, and water soil directly (not foliage).", "रोगी पत्तियाँ हटाएँ, हवा बढ़ाएँ व पत्तियों को भीगने से बचाएँ।", "Avoid unapproved synthetic pesticides on medicinal/edible Tulsi; ask KVK/AYUSH advisor first.", "औषधीय तुलसी पर बिना सलाह के रसायन न डालें; KVK से पूछें।", "Space plants well and give adequate morning sunlight.", "सुबह की धूप व उचित दूरी रखें।"),
    "Tulsi___Web_blight": ("tulsi", "fungal", "Web Blight (Tulsi)", "तुलसी का वेब ब्लाइट रोग", "Irregular tan-brown water-soaked patches often bridged by fine fungal strands.", "पत्तियों पर अनियमित भूरे गीले धब्बे और आपस में चिपकी पत्तियाँ।", "Rhizoctonia solani fungus active in warm wet dense beds.", "गर्म व गीले घने पौधों में सक्रिय फफूंद।", "Prune diseased shoots, improve drainage, and avoid overcrowding.", "रोगी टहनियाँ काटें व जल निकासी सही रखें।", "Consult KVK / medicinal plant advisor before any chemical treatment.", "किसी भी दवा से पहले KVK/विशेषज्ञ से सलाह लें।", "Use clean well-draining potting/field soil.", "जल निकासी वाली स्वच्छ मिट्टी का उपयोग करें।"),
    "Tulsi___Yellow_spot": ("tulsi", "fungal", "Yellow Spot (Tulsi)", "तुलसी में पीले धब्बे", "Distinct circular yellow spots scattered across green Tulsi leaves.", "हरी तुलसी की पत्तियों पर बिखरे हुए गोल पीले धब्बे।", "Possible fungal/viral spotting or early nutrient stress.", "संभावित फफूंद, वायरस या पोषण तनाव।", "Trim affected lower leaves and check watering/nutrition balance.", "रोगी निचली पत्तियाँ छांटें व सिंचाई-पोषण संतुलित रखें।", "Avoid harsh sprays on medicinal leaves; confirm cause with KVK.", "दवा से पहले KVK से कारण की पुष्टि करें।", "Keep surrounding weeds clear and scout regularly.", "आसपास की सफाई व नियमित निगरानी रखें।"),
    "Barley___Leaf_scald": ("barley", "fungal", "Leaf Scald (Barley)", "जौ का लीफ स्काल्ड (पत्ती झुलसन)", "Oval bluish-green water-soaked lesions drying into pale tan centers with dark brown borders.", "पत्तियों पर गहरे-भूरे किनारे वाले हल्के पीले-भूरे अंडाकार धब्बे।", "Rhynchosporium secalis fungus favored by cool wet weather.", "ठंडे व गीले मौसम में फैलने वाला फफूंद।", "Rotate barley away from infected stubble and plow under crop residue.", "फसल चक्र अपनाएँ व रोगी अवशेष मिट्टी में दबाएँ।", "Ask KVK for approved seed treatment / foliar fungicide guidance.", "KVK से अनुमोदित बीज उपचार व स्प्रे पूछें।", "Grow scald-resistant barley cultivars.", "प्रतिरोधी जौ किस्में बोएँ।"),
    "Barley___Net_blotch": ("barley", "fungal", "Net Blotch (Barley)", "जौ का नेट ब्लॉच (जालीदार धब्बा)", "Dark brown longitudinal and crosswise streaks forming a net-like pattern with yellow margins.", "पत्तियों पर पीले किनारे वाले गहरे-भूरे जालीदार धब्बे।", "Pyrenophora teres fungus carried on barley seed and stubble.", "बीज व पिछले अवशेषों से फैलने वाला फफूंद।", "Destroy volunteer barley and rotate with non-cereal crops for 2+ years.", "स्वयं उगे जौ हटाएँ व गैर-अनाज फसल चक्र अपनाएँ।", "Consult KVK for approved seed dressing or protectant fungicides.", "KVK से अनुमोदित बीज उपचार/फफूंदनाशक की पुष्टि करें।", "Sow certified clean seed.", "प्रमाणित रोग-मुक्त बीज ही बोएँ।"),
}

WAVE6J_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6J_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _hk, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6J_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6J_DISEASE_PROFILES[_hk] = _healthy(_ck, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6J_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6J_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
