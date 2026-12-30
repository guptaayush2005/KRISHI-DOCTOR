"""Agronomic disease & healthy crop profiles for Wave 6G (Pigeon Pea, Green Gram, Broccoli, Aloe Vera — 15 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6G_CROP_NAMES: dict[str, dict[str, str]] = {
    "pigeon_pea": {"en": "Pigeon Pea (Arhar / Tur)", "hi": "अरहर / तुअर", "es": "Guandú", "fr": "Pois d'Angole", "ar": "البازلاء الهندية"},
    "green_gram": {"en": "Green Gram (Moong)", "hi": "मूंग", "es": "Frijol mungo", "fr": "Haricot mungo", "ar": "بقلة الماش"},
    "broccoli": {"en": "Broccoli", "hi": "ब्रोकली", "es": "Brócoli", "fr": "Brocoli", "ar": "بروكلي"},
    "aloe_vera": {"en": "Aloe Vera", "hi": "एलोवेरा", "es": "Aloe vera", "fr": "Aloe vera", "ar": "الألوفيرا"},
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
        "symptoms": {"en": ["Uniform green foliage without major spots, yellowing, or chewing holes."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
        "causes": {"en": ["Good field hygiene, balanced nutrition, and proper drainage."], "hi": ["अच्छी देखभाल, संतुलित पोषण और सही जल निकासी।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy foliage."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, drainage, and weed-free borders."], "hi": ["उचित दूरी, जल निकासी और खेत की सफाई बनाए रखें।"]},
        "precautions": {"en": ["Re-scan if spots, mold, or yellowing appear later."], "hi": ["आगे लक्षण दिखने पर दोबारा जांच करें।"]},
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
    ("Pigeon_pea___healthy", "pigeon_pea", "Pigeon Pea (Arhar)", "अरहर"),
    ("Green_gram___healthy", "green_gram", "Green Gram (Moong)", "मूंग"),
    ("Broccoli___healthy", "broccoli", "Broccoli", "ब्रोकली"),
    ("Aloe_vera___healthy", "aloe_vera", "Aloe Vera", "एलोवेरा"),
]

_SPECS: dict[str, tuple] = {
    "Pigeon_pea___Leaf_spot": ("pigeon_pea", "fungal", "Leaf Spot (Pigeon Pea)", "अरहर का पत्ती धब्बा रोग", "Circular dark brown spots with yellow halos on leaves, leading to early defoliation.", "पत्तियों पर पीले घेरे वाले गोल गहरे-भूरे धब्बे।", "Cercospora / Alternaria fungus thriving in warm humid conditions.", "गर्म व नम मौसम में फैलने वाला फफूंद।", "Remove heavily spotted leaves and maintain good airflow between rows.", "अधिक रोगी पत्तियाँ हटाएँ व हवा का संचार बनाए रखें।", "Consult KVK for approved fungicide protectants if spots spread rapidly.", "तेजी से फैलने पर KVK से अनुमोदित फफूंदनाशक पूछें।", "Use certified seed and rotate pigeon pea with cereals.", "प्रमाणित बीज और फसल चक्र अपनाएँ।"),
    "Pigeon_pea___Leaf_webber": ("pigeon_pea", "pest", "Leaf Webber Damage (Pigeon Pea)", "अरहर का पत्ती लपेटक / वेबर कीट", "Top leaves webbed together with silk threads and chewed tissue inside.", "ऊपरी पत्तियाँ जाले में आपस में चिपकी और खाई हुई दिखती हैं।", "Grapholita / Maruca leaf-webbing caterpillars.", "पत्तियों को जोड़कर खाने वाली इल्ली।", "Hand-pick and destroy webbed clusters early; use neem-based sprays.", "शुरू में जाले वाले गुच्छे तोड़कर नष्ट करें व नीम तेल स्प्रे करें।", "Ask KVK before applying any insecticide during flowering.", "फूल आने के समय दवा से पहले KVK से सलाह लें।", "Install pheromone/light traps and scout weekly.", "खेत की साप्ताहिक निगरानी रखें।"),
    "Pigeon_pea___Sterility_mosaic": ("pigeon_pea", "viral", "Sterility Mosaic Disease (Pigeon Pea)", "अरहर का बंध्यता मोज़ेक रोग", "Pale green mosaic mottling, bushy stunted growth, and failure to flower.", "हल्के हरे चित्तीदार पत्ते, झाड़ीनुमा बौनापन और फूल न आना।", "Pigeonpea sterility mosaic virus transmitted by eriophyid mites.", "एरियोफाइड माइट कीट द्वारा फैलने वाला वायरस।", "Uproot and destroy infected plants early so mites do not spread.", "प्रभावित पौधे शुरू में ही उखाड़कर नष्ट करें।", "Ask KVK about mite-vector control and resistant cultivars.", "माइट नियंत्रण व प्रतिरोधी किस्मों हेतु KVK से मिलें।", "Grow SMD-resistant varieties and remove perennial volunteer pigeon pea.", "प्रतिरोधी किस्में बोएँ व पुराने पौधे हटाएँ।"),
    "Green_gram___Caterpillar": ("green_gram", "pest", "Caterpillar / Chewing Damage (Green Gram)", "मूंग में इल्ली क्षति", "Irregular chewed holes along leaf margins and skeletonized foliage.", "पत्तियों के किनारों पर अनियमित कटे छेद।", "Leaf-eating caterpillars feeding on tender moong leaves.", "कोमल पत्तियों को खाने वाली इल्लियाँ।", "Scout early morning, hand-pick larvae, and spray neem-based repellent.", "सुबह निगरानी करें व नीम तेल आधारित स्प्रे अपनाएँ।", "Consult KVK before chemical spraying if defoliation increases.", "अधिक क्षति होने पर KVK से अनुमोदित दवा पूछें।", "Keep field bunds weed-free and monitor with pheromone traps.", "मेड़ों को खरपतवार-मुक्त रखें।"),
    "Green_gram___Leaf_curl": ("green_gram", "viral", "Leaf Curl / Yellowing (Green Gram)", "मूंग का पत्ता मरोड़ रोग", "Upward or downward leaf curling, puckering, and stunted shoots.", "पत्तियों का मुड़ना, सिकुड़ना और पौधे की बढ़वार रुकना।", "Viral complex spread by sucking vectors (whiteflies / thrips).", "सफेद मक्खी / थ्रिप्स जैसे रसचूसक कीटों द्वारा फैला वायरस।", "Use yellow sticky traps and remove severely curled plants early.", "पीले चिपचिपे ट्रैप लगाएँ व गंभीर पौधे हटाएँ।", "Ask KVK about vector management rather than spraying unnecessarily.", "बिना सलाह के रसायन न डालें, KVK से पुष्टि करें।", "Sow resistant moong varieties and manage weeds early.", "प्रतिरोधी किस्में चुनें व खरपतवार नियंत्रित करें।"),
    "Broccoli___Alternaria_leaf_spot": ("broccoli", "fungal", "Alternaria Black Spot (Broccoli)", "ब्रोकली का अल्टरनेरिया काला धब्बा", "Dark brown-black circular spots with concentric rings on leaves.", "पत्तियों पर छल्लेदार गहरे काले-भूरे धब्बे।", "Alternaria brassicae/brassicicola fungus favored by leaf wetness.", "नमी व बारिश में फैलने वाला फफूंद।", "Avoid overhead watering and remove infected lower leaves.", "ऊपर से पानी देने से बचें व रोगी निचली पत्तियाँ हटाएँ।", "Confirm approved fungicide options with your local KVK.", "स्थानीय KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Rotate away from brassicas (cabbage/cauliflower) for 2–3 years.", "गोभी वर्गीय फसलों से 2–3 साल का चक्र अपनाएँ।"),
    "Broccoli___Black_rot": ("broccoli", "bacterial", "Black Rot (Broccoli)", "ब्रोकली का काला सड़न रोग (ब्लैक रॉट)", "V-shaped yellow lesions starting from leaf margins with darkened veins.", "पत्ती के किनारे से V-आकार का पीलापन और काली नसें।", "Seed- and splash-borne bacterium Xanthomonas campestris.", "बीज व बारिश की छींटों से फैलने वाला जीवाणु।", "Remove diseased leaves immediately and disinfect cutting tools.", "रोगी पत्तियाँ हटाएँ व औजार साफ रखें।", "Chemical sprays rarely cure established black rot; ask KVK for copper/management guidance.", "यह रोग दवा से मुश्किल से रुकता है, KVK से प्रबंधन पूछें।", "Use disease-free seed/transplants and drip irrigation.", "रोग-मुक्त बीज व टपक सिंचाई अपनाएँ।"),
    "Aloe_vera___Aloe_rust": ("aloe_vera", "fungal", "Aloe Rust", "एलोवेरा रतुआ रोग (रस्ट)", "Small round brown-black hardened spots or scabby pustules on fleshy leaves.", "गूदेदार पत्तियों पर छोटे काले-भूरे कठोर धब्बे।", "Fungus (often Phakopsora / secondary fungal infection) in humid stagnant air.", "उमस और बंद हवा में फैलने वाला फफूंद।", "Improve ventilation, avoid wetting leaves during irrigation, and trim worst spots.", "हवा का प्रवाह बढ़ाएँ व पत्तियों पर पानी न डालें।", "Ask KVK/horticulture officer before applying fungicides on medicinal plants.", "औषधीय पौधे पर दवा से पहले KVK/उद्यान अधिकारी से पूछें।", "Use well-draining sandy soil and proper plant spacing.", "जल निकासी वाली बलुई मिट्टी का उपयोग करें।"),
    "Aloe_vera___Anthracnose": ("aloe_vera", "fungal", "Anthracnose (Aloe Vera)", "एलोवेरा का एन्थ्रेक्नोज रोग", "Sunken dark water-soaked oval lesions that turn dry and brittle.", "पत्तियों पर धंसे हुए गहरे गीले या सूखे भूरे धब्बे।", "Colletotrichum fungus favored by wet warm foliage.", "नमी और गर्मी में फैलने वाला फफूंद।", "Prune affected leaves with clean blades and reduce watering frequency.", "साफ ब्लेड से रोगी हिस्से काटें व अधिक पानी बंद करें।", "Consult KVK/horticulture officer for safe approved management.", "सुरक्षित उपचार हेतु KVK से सलाह लें।", "Avoid overhead misting and waterlogging near roots.", "जड़ के पास जलभराव न होने दें।"),
    "Aloe_vera___Leaf_spot": ("aloe_vera", "fungal", "Leaf Spot (Aloe Vera)", "एलोवेरा पत्ती धब्बा रोग", "Scattered brown or black circular lesions across leaf surface.", "पत्ती की सतह पर बिखरे हुए भूरे या काले गोल धब्बे।", "Fungal/bacterial spotting encouraged by excess moisture or leaf injury.", "अधिक नमी या चोट के कारण पनपने वाले धब्बे।", "Cut out damaged tissue cleanly and ensure bright airflow.", "क्षतिग्रस्त हिस्सा साफ करके हटाएँ व धूप-हवा बढ़ाएँ।", "Confirm with horticulture officer before using chemical sprays.", "रासायनिक स्प्रे से पहले विशेषज्ञ से पुष्टि करें।", "Prevent physical bruising and let soil dry slightly between waterings.", "सिंचाई से पहले ऊपरी मिट्टी को थोड़ा सूखने दें।"),
    "Aloe_vera___Sunburn": ("aloe_vera", "abiotic", "Sunburn / Heat Stress (Aloe Vera)", "एलोवेरा में धूप की झुलसन (सनबर्न)", "Bleached reddish-brown or pale crispy patches on sun-facing sides of leaves.", "धूप वाली दिशा में पत्तियों का लाल-भूरा या फीका पड़कर सूखना।", "Excessive direct afternoon sunlight or sudden shift from shade to strong sun.", "अत्यधिक सीधी धूप या अचानक छाया से तेज धूप में रखना।", "Provide partial shade (30–50% shade net) during peak summer afternoons.", "तेज गर्मी में दोपहर की धूप से आंशिक छाया (शेड नेट) दें।", "No pesticide needed — this is non-infectious heat stress.", "यह बीमारी नहीं है, किसी कीटनाशक की जरूरत नहीं।", "Acclimate plants gradually to stronger sunlight and keep soil moderately moist.", "पौधों को धीरे-धीरे धूप के अनुकूल बनाएँ।"),
}

WAVE6G_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6G_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _hk, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6G_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6G_DISEASE_PROFILES[_hk] = _healthy(_ck, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6G_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6G_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
