"""Agronomic disease & healthy crop profiles for Wave 6F (Sesame, Sorghum — 10 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6F_CROP_NAMES: dict[str, dict[str, str]] = {
    "sesame": {"en": "Sesame (Til)", "hi": "तिल", "es": "Sésamo", "fr": "Sésame", "ar": "سمسم"},
    "sorghum": {"en": "Sorghum (Jowar)", "hi": "ज्वार", "es": "Sorgo", "fr": "Sorgho", "ar": "ذرة رفيعة"},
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

_SPECS: dict[str, tuple] = {
    "Sesame___Insect_damage": ("sesame", "pest", "Insect Leaf Damage (Sesame)", "तिल में कीट क्षति", "Chewed holes, skeletonized margins, or curled damaged sesame leaves.", "तिल की पत्तियों पर कटे किनारे, छेद या मुड़ी सतह।", "Leaf webber / caterpillar / sucking pests feeding on foliage.", "तिल के लीफ वेबर, इल्ली या रसचूसक कीट।", "Remove webbed leaves manually and spray neem-based repellent.", "जाले वाली पत्तियाँ हटाएँ व नीम तेल स्प्रे करें।", "Consult KVK before applying any insecticide if damage rises.", "प्रकोप बढ़ने पर दवा से पहले KVK से सलाह लें।", "Clear border weeds and scout evenings during flowering.", "फूल आने पर शाम को निगरानी रखें।"),
    "Sesame___Leaf_spot": ("sesame", "fungal", "Leaf Spot (Sesame)", "तिल का पत्ती धब्बा रोग", "Circular to irregular dark brown spots with pale centers on leaves.", "पत्तियों पर हल्के केंद्र वाले गोल गहरे-भूरे धब्बे।", "Cercospora/Alternaria fungus favored by warm humid rain.", "गर्म व बरसाती नमी में फैलने वाला फफूंद।", "Remove infected debris and avoid waterlogging.", "संक्रमित अवशेष हटाएँ व जलभराव रोकें।", "Ask KVK for approved fungicide protectants.", "KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Sow certified seed and rotate sesame with cereals.", "प्रमाणित बीज व फसल चक्र अपनाएँ।"),
    "Sesame___Yellowing_syndrome": ("sesame", "viral", "Yellowing Leaf Syndrome / Phyllody (Sesame)", "तिल का पीलापन / फायलोडी रोग", "Widespread leaf yellowing, chlorosis, stunting, or distorted green shoots.", "पत्तियों का व्यापक पीलापन, कमजोरी या मुड़े हुए अंकुर।", "Possible viral/phytoplasma yellowing (transmitted by leafhoppers) or nutrient stress.", "लीफहॉपर कीट द्वारा फैलने वाला फायलोडी/वायरस या पोषण तनाव।", "Rogue severely yellowed plants early and monitor leafhoppers with sticky traps.", "गंभीर पीले पौधे हटाएँ व ट्रैप से कीट जांचें।", "Confirm cause (phytoplasma vs nutrient) with KVK before treating.", "दवा से पहले KVK या Soil Health Card से पुष्टि करें।", "Use clean seed and control weed hosts around bunds.", "खेत की मेड़ साफ रखें।"),
    "Sorghum___Anthracnose_red_rot": ("sorghum", "fungal", "Anthracnose & Red Rot (Sorghum)", "ज्वार का एन्थ्रेक्नोज और लाल सड़न", "Elliptical tan-red lesions with dark rims on leaves and reddish inner stalk rot.", "पत्तियों पर लाल-भूरे धब्बे और तने के अंदर लाल सड़न।", "Colletotrichum sublineola fungus spread by rain splash.", "बारिश की छींटों से फैलने वाला फफूंद।", "Destroy infected stubble after harvest and rotate with legumes.", "कटाई के बाद रोगी अवशेष नष्ट करें व दलहन से चक्र अपनाएँ।", "Ask KVK for approved seed treatment / foliar guidance.", "KVK से अनुमोदित बीज उपचार व प्रबंधन पूछें।", "Grow resistant sorghum hybrids.", "प्रतिरोधी ज्वार किस्में बोएँ।"),
    "Sorghum___Covered_kernel_smut": ("sorghum", "fungal", "Covered Kernel Smut (Sorghum)", "ज्वार का ढका दाना कंडुआ रोग", "Individual grains replaced by creamy/grey oval sacs filled with black spores.", "भुट्टे के दानों की जगह काले पाउडर से भरी सफेद-सलेटी थैलियाँ।", "Seed-borne fungus Sporisorium sorghi.", "संक्रमित बीज द्वारा फैलने वाला फफूंद।", "Bag smutted heads carefully before cutting to stop spore release.", "काटने से पहले संक्रमित भुट्टे थैली से ढकें।", "Prevent via KVK-recommended seed treatment before next sowing.", "अगली बुआई से पहले KVK अनुमोदित बीज उपचार करें।", "Never save seed from smutted fields.", "रोगी खेत का बीज अगले साल न बोएँ।"),
    "Sorghum___Grain_mold": ("sorghum", "fungal", "Cereal Grain Mold (Sorghum)", "ज्वार का दाना फफूंद (ग्रेन मोल्ड)", "White, pink, or black powdery fungal growth covering developing panicle grains.", "दाने भरते समय भुट्टे पर सफेद, गुलाबी या काली फफूंद।", "Fungal complex favored by late rains during grain maturation.", "दाना पकते समय बारिश व नमी में तेजी से फैलता है।", "Harvest promptly once grains reach physiological maturity and dry well.", "समय पर कटाई करें व दानों को अच्छी तरह सुखाएँ।", "Confirm with KVK — moldy grain must be checked before food/feed use.", "फफूंद लगे दाने उपयोग से पहले KVK/जांच से सत्यापित करें।", "Choose early/mold-tolerant hybrids matching monsoon end.", "फफूंद-सहिष्णु किस्में चुनें।"),
    "Sorghum___Head_smut": ("sorghum", "fungal", "Head Smut (Sorghum)", "ज्वार का सिर कंडुआ (हेड स्मट)", "Entire panicle replaced by a large white-covered gall breaking into black soot.", "पूरा भुट्टा सफेद झिल्ली वाली काली कंडुआ गाँठ में बदल जाता है।", "Soil-borne fungus Sporisorium reilianum.", "मिट्टी-जनित कंडुआ फफूंद।", "Cut and bury/burn smutted heads before membranes burst.", "झिल्ली फटने से पहले संक्रमित भुट्टे हटाकर नष्ट करें।", "Ask KVK for resistant hybrids and soil-rotation protocols.", "प्रतिरोधी किस्म व फसल चक्र हेतु KVK से मिलें।", "Rotate away from sorghum/maize for 3+ years.", "लंबे फसल चक्र अपनाएँ।"),
    "Sorghum___Loose_smut": ("sorghum", "fungal", "Loose Smut (Sorghum)", "ज्वार का खुला कंडुआ (लूज स्मट)", "Panicles turn into open powdery black spore masses dispersing in wind.", "भुट्टा हवा में उड़ने वाले खुले काले पाउडर में बदल जाता है।", "Seed-borne fungus Sporisorium cruentum.", "संक्रमित बीज द्वारा फैलने वाला फफूंद।", "Bag and remove affected heads early before wind dispersal.", "हवा में उड़ने से पहले रोगी भुट्टे थैली से ढककर हटाएँ।", "Prevent next season with KVK-approved seed treatment.", "अगली बुआई में KVK अनुमोदित बीज उपचार अपनाएँ।", "Use certified clean sorghum seed.", "प्रमाणित रोग-मुक्त बीज ही बोएँ।"),
    "Sorghum___Rust": ("sorghum", "fungal", "Sorghum Rust", "ज्वार का रतुआ रोग (रस्ट)", "Elongated reddish-brown raised pustules scattered along leaf blades.", "पत्तियों पर लंबे लाल-भूरे उभरे फफोले।", "Fungus Puccinia purpurea favored by cool humid weather.", "ठंडे व नमी वाले मौसम में हवा से फैलता है।", "Avoid excessive nitrogen and remove infected volunteer stalks.", "अधिक यूरिया से बचें व स्वयं उगे पौधे हटाएँ।", "Consult KVK about approved fungicides only if severe.", "गंभीर स्थिति में KVK से अनुमोदित दवा पूछें।", "Plant rust-resistant sorghum varieties.", "रतुआ-रोधी किस्में बोएँ।"),
}

WAVE6F_DISEASE_NAMES: dict[str, dict[str, str]] = {
    "Sesame___healthy": {"en": "Healthy Sesame Leaf", "hi": "स्वस्थ तिल की पत्ती"},
}
WAVE6F_DISEASE_PROFILES: dict[str, dict[str, Any]] = {
    "Sesame___healthy": _healthy("sesame", "Sesame (Til)", "तिल"),
}

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6F_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6F_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
