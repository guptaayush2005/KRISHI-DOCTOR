"""Agronomic disease & healthy crop profiles for Wave 6I (Garlic, Rubber — 10 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6I_CROP_NAMES: dict[str, dict[str, str]] = {
    "garlic": {"en": "Garlic (Lahsun)", "hi": "लहसुन", "es": "Ajo", "fr": "Ail", "ar": "ثوم"},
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
        "symptoms": {"en": ["Uniform green foliage without tipburn, spots, or blight lesions."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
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
    ("Rubber___healthy", "rubber", "Rubber", "रबर"),
]

_SPECS: dict[str, tuple] = {
    "Garlic___Tipburn": ("garlic", "abiotic", "Tipburn / Leaf Tip Drying (Garlic)", "लहसुन में टिपबर्न (पत्ती की नोक सूखना)", "Yellowing and dry brown scorching starting at the tips of garlic leaves and moving downward.", "लहसुन की पत्तियों की नोक से पीलापन व भूरा सूखना।", "Moisture stress, high salinity/heat, calcium/nutrient imbalance, or early blight/thrips stress.", "पानी की कमी, लवणता/गर्मी, पोषण असंतुलन या शुरुआती थ्रिप्स/फफूंद तनाव।", "Maintain even irrigation and check soil moisture; avoid excessive nitrogen.", "नियमित संतुलित सिंचाई दें और अधिक यूरिया से बचें।", "Test soil and rule out thrips/Stemphylium blight with KVK before spraying.", "स्प्रे से पहले मिट्टी जांच व थ्रिप्स/ब्लाइट की पुष्टि KVK से करें।", "Mulch rows and avoid sudden drought-to-flood watering.", "मल्चिंग अपनाएँ व जल निकासी सही रखें।"),
    "Rubber___Abnormal": ("rubber", "abiotic", "Abnormal Leaf Fall / Stress (Rubber)", "रबर में असामान्य पत्ती विकृति / तनाव", "Distorted, discolored, or abnormal leaf development compared with healthy rubber foliage.", "सामान्य हरी पत्ती की तुलना में रंग, आकार या बनावट में असामान्यता।", "Seasonal abiotic stress, physiological leaf fall, or early infection.", "मौसमी तनाव, पोषण कमी या शुरुआती रोग संक्रमण।", "Monitor canopy and collect fallen affected leaves; check soil moisture and drainage.", "गिरी पत्तियाँ इकट्ठा करें और मिट्टी नमी व जल निकासी जांचें।", "Consult KVK / Rubber Board officer for accurate diagnosis before treating.", "उपचार से पहले KVK या रबर बोर्ड अधिकारी से पुष्टि करें।", "Maintain balanced plantation nutrition and proper spacing.", "संतुलित पोषण और उचित दूरी बनाए रखें।"),
    "Rubber___Anthracnose": ("rubber", "fungal", "Anthracnose (Rubber)", "रबर का एन्थ्रेक्नोज रोग", "Dark sunken brown lesions often causing crinkling and premature fall of young rubber leaves.", "नई पत्तियों पर गहरे धंसे भूरे धब्बे और समय से पहले पत्ती झड़ना।", "Colletotrichum gloeosporioides fungus thriving in wet humid monsoon weather.", "बरसाती उमस में तेजी से फैलने वाला फफूंद।", "Collect and destroy fallen diseased leaves to lower inoculum.", "गिरी हुई रोगी पत्तियाँ इकट्ठा कर नष्ट करें।", "Ask Rubber Board / KVK for approved fungicide guidance.", "रबर बोर्ड/KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Encourage good canopy aeration during wet seasons.", "बरसात में बाग में हवा का प्रवाह बनाए रखें।"),
    "Rubber___Black_spot": ("rubber", "fungal", "Black Spot / Bird's Eye Spot (Rubber)", "रबर का काला धब्बा रोग", "Circular black-to-dark-brown spots scattered across leaf blades.", "पत्तियों पर गोल काले या गहरे भूरे धब्बे।", "Fungal leaf spot favored by high humidity and shaded lower canopies.", "उमस और छायादार निचली पत्तियों में फैलने वाला फफूंद।", "Prune low crowded branches for light/airflow and remove heavily spotted debris.", "घनी निचली टहनियाँ छांटें व रोगी अवशेष हटाएँ।", "Confirm approved protectant options with Rubber Board / KVK.", "KVK/रबर बोर्ड से अनुमोदित दवा की सलाह लें।", "Maintain healthy nursery sanitation.", "नर्सरी में सफाई बनाए रखें।"),
    "Rubber___Dry_leaf": ("rubber", "abiotic", "Dry Leaf / Scorch (Rubber)", "रबर में पत्ती सूखना / झुलसन", "Dry papery brown areas along leaf margins or entire leaf desiccation.", "पत्ती के किनारों या पूरी पत्ती का भूरा पड़कर सूखना।", "Drought stress, extreme heat, senescence, or root/vascular stress.", "सूखा, अधिक गर्मी, पुरानी पत्ती या जड़ संबंधी तनाव।", "Mulch tree basins and ensure moisture conservation during dry spells.", "पेड़ के थाले में मल्चिंग व नमी संरक्षण करें।", "No fungicide needed for heat/drought drying; consult KVK if spreading rapidly.", "सूखे के कारण हुए सूखने में दवा न डालें; बढ़ने पर KVK से मिलें।", "Practice proper dry-season weed and moisture management.", "गर्मी में नमी संरक्षण अपनाएँ।"),
    "Rubber___Leaf_blight": ("rubber", "fungal", "Leaf Blight (Rubber)", "रबर का पत्ती झुलसा (ब्लाइट)", "Expanding irregular brown blighted patches coalescing across rubber foliage.", "पत्तियों पर तेजी से फैलते बड़े भूरे झुलसे धब्बे।", "Fungal blight (e.g., Corynespora / Phytophthora complex) under prolonged wetness.", "लगातार बारिश व नमी में फैलने वाला झुलसा फफूंद।", "Sanitize fallen foliage and avoid excessive canopy crowding.", "गिरी पत्तियाँ हटाएँ व छत्र छाया नियंत्रित रखें।", "Consult Rubber Board / KVK immediately for approved management.", "रबर बोर्ड/KVK से तुरंत अनुमोदित प्रबंधन पूछें।", "Plant tolerant rubber clones recommended for your region.", "क्षेत्र-अनुकूल प्रतिरोधी क्लोन चुनें।"),
    "Rubber___Leaf_spot": ("rubber", "fungal", "Leaf Spot (Rubber)", "रबर का पत्ती धब्बा रोग", "Distinct brown or tan circular leaf spots with darker borders.", "पत्तियों पर गहरे किनारे वाले गोल भूरे धब्बे।", "Fungal leaf-spotting pathogens active during damp warm spells.", "गर्म व नम मौसम में सक्रिय फफूंद।", "Remove fallen leaves and maintain balanced potassium/nitrogen nutrition.", "गिरी पत्तियाँ हटाएँ व संतुलित खाद दें।", "Ask KVK / Rubber Board before applying any fungicide.", "किसी भी स्प्रे से पहले KVK/रबर बोर्ड से पूछें।", "Keep plantation drainage unobstructed.", "बाग की जल निकासी साफ रखें।"),
    "Rubber___Powdery_mildew": ("rubber", "fungal", "Powdery Mildew (Rubber)", "रबर का चूर्णिल आसिता (सफेद फफूंद)", "White powdery fungal coating on tender young leaves causing distortion and drop.", "नई कोमल पत्तियों पर सफेद चूर्ण जैसी परत और पत्ती झड़ना।", "Oidium heveae fungus thriving during cool misty refoliation periods.", "नई पत्ती आते समय ठंडे व धुंधले मौसम में फैलता है।", "Monitor young flushes closely during refoliation and maintain balanced nutrition.", "नई पत्तियों के समय विशेष निगरानी रखें।", "Consult Rubber Board / KVK for approved sulfur/fungicide dusting or sprays.", "रबर बोर्ड/KVK से अनुमोदित सल्फर/दवा प्रबंधन पूछें।", "Plant mildew-tolerant clones in cool humid zones.", "ठंडे इलाकों में प्रतिरोधी किस्में लगाएँ।"),
}

WAVE6I_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6I_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _hk, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6I_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6I_DISEASE_PROFILES[_hk] = _healthy(_ck, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6I_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6I_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
