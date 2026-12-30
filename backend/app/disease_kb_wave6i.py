"""Agronomic disease & healthy crop profiles for Wave 6I (Rubber — 4 trained classes, BDRubberLeaf v4 CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
NOTE: Garlic (wcgx6bbvw7) is served by Wave 6J (wave6j-effv2s-int8-9c), not Wave 6I.
"""

from typing import Any

WAVE6I_CROP_NAMES: dict[str, dict[str, str]] = {
    "rubber": {"en": "Rubber", "hi": "रबर", "es": "Caucho", "fr": "Caoutchouc", "ar": "مطاط"},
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
        "symptoms": {"en": ["Uniform green foliage without spots or drying lesions."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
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


WAVE6I_DISEASE_NAMES: dict[str, dict[str, str]] = {
    "Rubber___healthy": {"en": "Healthy Rubber Leaf", "hi": "स्वस्थ रबर की पत्ती"},
}
WAVE6I_DISEASE_PROFILES: dict[str, dict[str, Any]] = {
    "Rubber___healthy": _healthy("rubber", "Rubber", "रबर"),
}

_SPECS: dict[str, tuple] = {
    "Rubber___Anthracnose": ("rubber", "fungal", "Anthracnose (Rubber)", "रबर का एन्थ्रेक्नोज रोग", "Dark sunken brown lesions often causing crinkling and premature fall of young rubber leaves.", "नई पत्तियों पर गहरे धंसे भूरे धब्बे और समय से पहले पत्ती झड़ना।", "Colletotrichum gloeosporioides fungus thriving in wet humid monsoon weather.", "बरसाती उमस में तेजी से फैलने वाला फफूंद।", "Collect and destroy fallen diseased leaves to lower inoculum.", "गिरी हुई रोगी पत्तियाँ इकट्ठा कर नष्ट करें।", "Ask Rubber Board / KVK for approved fungicide guidance.", "रबर बोर्ड/KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Encourage good canopy aeration during wet seasons.", "बरसात में बाग में हवा का प्रवाह बनाए रखें।"),
    "Rubber___Dry_leaf": ("rubber", "abiotic", "Dry Leaf / Scorch (Rubber)", "रबर में पत्ती सूखना / झुलसन", "Dry papery brown areas along leaf margins or entire leaf desiccation.", "पत्ती के किनारों या पूरी पत्ती का भूरा पड़कर सूखना।", "Drought stress, extreme heat, senescence, or root/vascular stress.", "सूखा, अधिक गर्मी, पुरानी पत्ती या जड़ संबंधी तनाव।", "Mulch tree basins and ensure moisture conservation during dry spells.", "पेड़ के थाले में मल्चिंग व नमी संरक्षण करें।", "No fungicide needed for heat/drought drying; consult KVK if spreading rapidly.", "सूखे के कारण हुए सूखने में दवा न डालें; बढ़ने पर KVK से मिलें।", "Practice proper dry-season weed and moisture management.", "गर्मी में नमी संरक्षण अपनाएँ।"),
    "Rubber___Leaf_spot": ("rubber", "fungal", "Leaf Spot (Rubber)", "रबर का पत्ती धब्बा रोग", "Distinct brown or tan circular leaf spots with darker borders.", "पत्तियों पर गहरे किनारे वाले गोल भूरे धब्बे।", "Fungal leaf-spotting pathogens active during damp warm spells.", "गर्म व नम मौसम में सक्रिय फफूंद।", "Remove fallen leaves and maintain balanced potassium/nitrogen nutrition.", "गिरी पत्तियाँ हटाएँ व संतुलित खाद दें।", "Ask KVK / Rubber Board before applying any fungicide.", "किसी भी स्प्रे से पहले KVK/रबर बोर्ड से पूछें।", "Keep plantation drainage unobstructed.", "बाग की जल निकासी साफ रखें।"),
}

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6I_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6I_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
