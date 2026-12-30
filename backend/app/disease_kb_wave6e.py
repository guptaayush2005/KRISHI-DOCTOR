"""Agronomic disease & healthy crop profiles for Wave 6E (Spinach, Mustard, Coffee — 12 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6E_CROP_NAMES: dict[str, dict[str, str]] = {
    "spinach": {"en": "Spinach (Palak)", "hi": "पालक", "es": "Espinaca", "fr": "Épinard", "ar": "سبانخ"},
    "mustard": {"en": "Mustard (Sarson)", "hi": "सरसों", "es": "Mostaza", "fr": "Moutarde", "ar": "خردل"},
    "coffee": {"en": "Coffee", "hi": "कॉफ़ी", "es": "Café", "fr": "Café", "ar": "قهوة"},
}

def _healthy(crop_key: str, en: str, hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en} leaf appears healthy with no clear visible disease or pest damage.",
            "hi": f"इस फोटो में आपकी {hi} की पत्ती स्वस्थ दिख रही है और किसी बीमारी या कीट के स्पष्ट लक्षण नहीं हैं।",
        },
        "symptoms": {"en": ["Uniform healthy green foliage without major spots, holes, or rust."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
        "causes": {"en": ["Good field hygiene, balanced nutrition, and timely care."], "hi": ["अच्छी देखभाल और संतुलित पोषण।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy foliage."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, drainage, and weed-free borders."], "hi": ["सही दूरी, जल निकासी और खेत की सफाई बनाए रखें।"]},
        "precautions": {"en": ["Re-scan if spots, holes, or yellowing appear later."], "hi": ["आगे लक्षण दिखने पर दोबारा जांच करें।"]},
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

_SPECS: dict[str, tuple] = {
    "Spinach___Anthracnose": ("spinach", "fungal", "Anthracnose (Spinach)", "पालक का एन्थ्रेक्नोज रोग", "Circular sunken brownish-tan spots with dark rims on leaves.", "पत्तियों पर गहरे किनारे वाले गोल भूरे धब्बे।", "Colletotrichum fungus favored by warm wet conditions.", "गर्म व नम मौसम में फैलने वाला फफूंद।", "Remove heavily infected leaves and avoid overhead watering.", "संक्रमित पत्तियाँ हटाएँ व ऊपर से पानी न दें।", "Ask KVK for leafy-vegetable-safe guidance before spraying.", "पत्तेदार सब्ज़ी के लिए KVK से सुरक्षित सलाह लें।", "Use clean seeds and proper row spacing.", "स्वस्थ बीज और सही दूरी अपनाएँ।"),
    "Spinach___Bacterial_spot": ("spinach", "bacterial", "Bacterial Spot (Spinach)", "पालक का जीवाणु पत्ती धब्बा", "Small water-soaked dark specks turning brown and papery.", "छोटे गहरे पानी जैसे धब्बे जो बाद में भूरे पड़ते हैं।", "Bacterial leaf-spot pathogen spread by rain splash.", "बारिश की छींटों से फैलने वाला जीवाणु।", "Harvest clean areas first and clear fallen debris.", "खेत साफ रखें व गिरी पत्तियाँ हटाएँ।", "Confirm leafy-crop-safe treatments with KVK.", "केवल KVK से अनुमोदित सुरक्षित उपाय अपनाएँ।", "Avoid working when foliage is wet and rotate crops.", "गीली फसल में काम न करें व फसल चक्र अपनाएँ।"),
    "Spinach___Downy_mildew": ("spinach", "fungal", "Downy Mildew (Spinach)", "पालक का डाउनी मिल्ड्यू", "Yellowish patches on upper leaves with greyish-purple mold beneath.", "ऊपर पीले धब्बे और नीचे हल्की सलेटी फफूंद।", "Oomycete mildew thriving in cool damp morning dew.", "ठंड व ओस की नमी में तेजी से फैलता है।", "Ensure good air circulation and soil-level irrigation.", "हवा का संचार बढ़ाएँ व जड़ पर सिंचाई करें।", "Consult KVK for safe registered options.", "KVK से अनुमोदित सुरक्षित उपाय पूछें।", "Use tolerant cultivars and well-drained beds.", "सहिष्णु किस्में व जल निकासी अपनाएँ।"),
    "Spinach___Pest_damage": ("spinach", "pest", "Insect Pest Damage (Spinach)", "पालक में कीट क्षति", "Chewed holes, scraped patches, or leaf miner tunnels.", "पत्तियों में छेद, कटे किनारे या सुरंग जैसे निशान।", "Chewing caterpillars/beetles or leaf-mining pests.", "पत्ती खाने वाले कीट या लीफ माइनर।", "Hand-pick pests and use gentle neem-based protection if needed.", "कीट हाथ से हटाएँ व हल्का नीम स्प्रे अपनाएँ।", "Avoid harsh chemical residues on leafy greens; consult KVK.", "पत्तेदार सब्ज़ी पर बिना KVK सलाह के रसायन न छिड़कें।", "Use insect nets and keep weed hosts cleared.", "कीट जाल व सफाई बनाए रखें।"),
    "Mustard___Flea_beetle_mild": ("mustard", "pest", "Mild Flea Beetle Damage (Mustard)", "सरसों में हल्का पिसू भृंग (फ्ली बीटल) प्रकोप", "Small scattered 'shot-holes' on young mustard cotyledons/leaves.", "सरसों की नई पत्तियों पर थोड़े छोटे गोल छेद।", "Early-season flea beetles (Phyllotreta spp.) feeding on seedlings.", "सरसों का पिसू भृंग कीट (शुरुआती अवस्था)।", "Scout seedlings daily; keep field borders weed-free.", "रोजाना निगरानी करें व मेड़ साफ रखें।", "Usually below spray threshold — monitor before treating.", "हल्के प्रकोप में तुरंत स्प्रे आवश्यक नहीं; निगरानी रखें।", "Timely sowing and vigorous healthy seedlings tolerate mild feeding.", "समय पर बुआई से फसल सुरक्षित रहती है।"),
    "Mustard___Flea_beetle_moderate": ("mustard", "pest", "Moderate Flea Beetle Damage (Mustard)", "सरसों में मध्यम पिसू भृंग प्रकोप", "Noticeable clusters of shot-holes weakening young mustard leaves.", "नई पत्तियों पर कई छोटे गोल छेद व पौधे पर तनाव।", "Active flea beetle feeding on mustard foliage.", "पिसू भृंग कीट का मध्यम प्रकोप।", "Use neem-based repellent/oil and remove alternate crucifer weeds.", "नीम तेल आधारित स्प्रे व जंगली खरपतवार साफ करें।", "If damage rises quickly, consult KVK for approved threshold control.", "नुकसान बढ़ने पर KVK से अनुमोदित नियंत्रण पूछें।", "Maintain proper moisture so seedlings outgrow feeding.", "संतुलित नमी से पौधों की वृद्धि तेज रखें।"),
    "Mustard___Flea_beetle_severe": ("mustard", "pest", "Severe Flea Beetle Damage (Mustard)", "सरसों में गंभीर पिसू भृंग प्रकोप", "Heavy shot-hole skeletonization stalling early seedling growth.", "पत्तियाँ बुरी तरह छलनी होकर पौधे की बढ़वार रुक जाना।", "Heavy infestation of flea beetles (Phyllotreta spp.).", "पिसू भृंग कीट का गंभीर प्रकोप।", "Remove weed hosts immediately and support plants with light irrigation.", "खरपतवार हटाएँ व हल्की सिंचाई से पौधों को सहारा दें।", "Consult local KVK/agriculture officer urgently for approved insecticide.", "तुरंत स्थानीय KVK या कृषि अधिकारी से अनुमोदित दवा की सलाह लें।", "Use recommended seed treatment before next Rabi season.", "अगली बुआई में अनुशंसित बीज उपचार अपनाएँ।"),
    "Coffee___Leaf_rust": ("coffee", "fungal", "Coffee Leaf Rust (Roya)", "कॉफ़ी का पत्ती रतुआ रोग (रोया)", "Yellow-orange powdery pustules underneath coffee leaves causing defoliation.", "पत्ती की निचली सतह पर नारंगी-पीले पाउडर जैसे धब्बे।", "Fungus Hemileia vastatrix spreading in warm humid plantations.", "गर्म व नम बागानों में हवा से फैलने वाला फफूंद।", "Prune shaded canopy for airflow and improve potassium nutrition.", "छंटाई कर हवा-धूप आने दें व पोटाश खाद दें।", "Consult Coffee Board/KVK for approved copper fungicides.", "KVK/कॉफ़ी बोर्ड से अनुमोदित कॉपर स्प्रे पूछें।", "Plant rust-resistant coffee cultivars and maintain healthy shade.", "रतुआ-रोधी किस्में व संतुलित छाया रखें।"),
    "Coffee___Leaf_spot": ("coffee", "fungal", "American Leaf Spot (Ojo de Gallo)", "कॉफ़ी का पत्ती धब्बा रोग (ओजो डी गैलो)", "Circular pale-tan spots with dark rims resembling an 'eye' on leaves.", "पत्तियों पर आँख जैसे गोल हल्के-भूरे धब्बे।", "Fungus Mycena citricolor favored by dense shade and persistent rain.", "घनी छांव व लगातार बारिश में फैलने वाला फफूंद।", "Thin excessive shade canopy and remove heavily fallen debris.", "अधिक छाया की छंटाई करें व गिरी पत्तियाँ साफ करें।", "Ask Coffee Board/KVK for registered fungicide guidance.", "KVK/कॉफ़ी बोर्ड से अनुमोदित दवा पूछें।", "Maintain drainage and proper bush spacing.", "जल निकासी व सही दूरी बनाए रखें।"),
}

WAVE6E_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6E_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _pref, _ckey, _en, _hi in (
    ("Spinach", "spinach", "Spinach (Palak)", "पालक"),
    ("Mustard", "mustard", "Mustard (Sarson)", "सरसों"),
    ("Coffee", "coffee", "Coffee", "कॉफ़ी"),
):
    _hk = f"{_pref}___healthy"
    WAVE6E_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6E_DISEASE_PROFILES[_hk] = _healthy(_ckey, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6E_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6E_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
