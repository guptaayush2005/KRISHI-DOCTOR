"""Agronomic disease & healthy crop profiles for Wave 6D (Turmeric, Pineapple, Onion, Watermelon — 12 classes).

Trained strictly on MD5-deduplicated CC BY 4.0 originals (zero augmented copies, zero Onion bulb images, zero Pineapple fruit images).
Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6D_CROP_NAMES: dict[str, dict[str, str]] = {
    "turmeric": {"en": "Turmeric (Haldi)", "hi": "हल्दी", "es": "Cúrcuma", "fr": "Curcuma", "ar": "كركم"},
    "pineapple": {"en": "Pineapple", "hi": "अनानास", "es": "Piña", "fr": "Ananas", "ar": "أناناس"},
    "onion": {"en": "Onion", "hi": "प्याज़", "es": "Cebolla", "fr": "Oignon", "ar": "بصل"},
    "watermelon": {"en": "Watermelon", "hi": "तरबूज", "es": "Sandía", "fr": "Pastèque", "ar": "بطيخ"},
}

def _healthy(crop_key: str, en: str, hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en} leaf appears healthy with no clear visible disease lesions.",
            "hi": f"इस फोटो में आपकी {hi} की पत्ती स्वस्थ दिख रही है और किसी बीमारी के स्पष्ट लक्षण नहीं हैं।",
        },
        "symptoms": {"en": ["Uniform green color with intact leaf edges and no major spots or blights."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
        "causes": {"en": ["Good field hygiene, balanced nutrition, and proper drainage."], "hi": ["अच्छी देखभाल, संतुलित पोषण और सही जल निकासी।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy foliage."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, drainage, and weed-free borders."], "hi": ["उचित दूरी, जल निकासी और खरपतवार नियंत्रण रखें।"]},
        "precautions": {"en": ["Re-scan if spots, yellowing, or insect damage appears later."], "hi": ["आगे लक्षण दिखने पर दोबारा जांच करें।"]},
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
    "Turmeric___Aphids_disease": ("turmeric", "pest", "Aphid Infestation / Damage (Turmeric)", "हल्दी में माहू (एफिड) क्षति", "Clusters of soft-bodied sucking pests causing yellowing and curling of leaves.", "पत्तियों पर छोटे रसचूसक माहू कीट और पीलापन/सिकुड़न।", "Sucking aphid pests (and associated sooty mold/stress).", "माहू (एफिड) कीट का प्रकोप।", "Spray neem-oil/soap solution targeting leaf undersides and encourage ladybirds.", "पत्ती के नीचे नीम तेल स्प्रे करें व मित्र कीट बचाएँ।", "Use KVK-approved sucking-pest treatment only if threshold exceeded.", "केवल अधिक प्रकोप पर KVK से सलाह लें।", "Remove alternate weed hosts around field bunds.", "मेड़ों के खरपतवार साफ रखें।"),
    "Turmeric___Blotch": ("turmeric", "fungal", "Leaf Blotch (Turmeric)", "हल्दी का पत्ती धब्बा / झुलसा (ब्लॉच)", "Numerous small oval reddish-brown blotches along leaf veins merging into dry areas.", "पत्तियों की नसों के साथ लाल-भूरे छोटे अंडाकार धब्बे जो बाद में सूखते हैं।", "Taphrina maculans fungus favored by cool humid weather.", "ठंडे व नम मौसम में फैलने वाला फफूंद।", "Remove severely blighted older leaves and improve field drainage.", "अधिक संक्रमित पुरानी पत्तियाँ हटाएँ व जल निकासी सुधारें।", "Consult KVK about approved mancozeb/copper protectants if spreading.", "फैलाव रोकने हेतु KVK से अनुमोदित फफूंदनाशक पूछें।", "Use disease-free seed rhizomes and crop rotation.", "रोग-मुक्त बीज कंद व फसल चक्र अपनाएँ।"),
    "Turmeric___Leaf_spot": ("turmeric", "fungal", "Leaf Spot (Turmeric)", "हल्दी का पत्ती धब्बा रोग", "Elliptical brown spots with greyish-white centers and yellow halos.", "सलेटी-सफेद केंद्र व पीले किनारे वाले अंडाकार भूरे धब्बे।", "Colletotrichum capsici fungus thriving in monsoon humidity.", "बरसाती नमी में तेजी से फैलने वाला फफूंद।", "Maintain proper shade/spacing and prune dead leaves.", "उचित दूरी रखें व सूखी संक्रमित पत्तियाँ हटाएँ।", "Ask KVK for registered fungicide guidance before spraying.", "स्प्रे से पहले KVK से अनुमोदित दवा की पुष्टि करें।", "Treat healthy seed rhizomes and rotate away from ginger/chilli.", "स्वस्थ बीज चुनें व फसल चक्र अपनाएँ।"),
    "Pineapple___Leaf_spot": ("pineapple", "fungal", "Leaf Spot (Pineapple)", "अनानास का पत्ती धब्बा रोग", "Discrete brown/greyish spots with dark margins on spiny leaves.", "पत्तियों पर गहरे किनारे वाले भूरे/सलेटी धब्बे।", "Fungal leaf-spot complex in warm humid tropical gardens.", "गर्म व नम वातावरण में फैलने वाला फफूंद।", "Remove heavily spotted outer leaves and maintain basin drainage.", "संक्रमित बाहरी पत्तियाँ हटाएँ व जल निकासी रखें।", "Consult horticulture officer/KVK for approved copper/mancozeb sprays.", "KVK या बागवानी अधिकारी से अनुमोदित दवा पूछें।", "Avoid overhead evening watering and plant healthy suckers.", "शाम को ऊपर से सिंचाई न करें व स्वस्थ पौध लगाएँ।"),
    "Onion___Unhealthy_leaf": ("onion", "fungal", "Unhealthy / Stressed Onion Leaf", "प्याज़ की अस्वस्थ / रोगग्रस्त पत्ती", "Yellowing, tip drying, spotting, or blight-like discoloration on onion leaves.", "प्याज़ की पत्तियों पर पीलापन, नोक सूखना या धब्बे/झुलसा जैसे लक्षण।", "Possible fungal blight (purple blotch/Stemphylium), thrips, or moisture stress. Binary leaf screening only — NOT a specific pathogen ID.", "फफूंद झुलसा, थ्रिप्स कीट या नमी तनाव हो सकता है (यह मॉडल केवल स्वस्थ vs अस्वस्थ पत्ती अलग करता है)।", "Inspect closely for purple spots or tiny thrips; improve drainage and airflow.", "ध्यान से बैंगनी धब्बे या बारीक थ्रिप्स कीट जांचें व जल निकासी सही रखें।", "Confirm exact disease/pest with KVK or an expert before applying any pesticide.", "सटीक रोग/कीट पहचान के लिए दवा से पहले KVK या विशेषज्ञ से पुष्टि करें।", "Rotate onion away from garlic and avoid waterlogging.", "लहसुन/प्याज़ के बिना फसल चक्र अपनाएँ।"),
    "Watermelon___Anthracnose": ("watermelon", "fungal", "Anthracnose (Watermelon)", "तरबूज का एन्थ्रेक्नोज रोग", "Irregular dark brown-black sunken spots on leaves, petioles, and stems.", "पत्तियों व बेलों पर काले-भूरे धंसे धब्बे।", "Colletotrichum orbiculare fungus spread by rain splash.", "बारिश की छींटों से फैलने वाला फफूंद।", "Remove infected vines and avoid working in wet fields.", "संक्रमित बेलें हटाएँ व गीले खेत में काम न करें।", "Ask KVK for registered fungicide protectants.", "KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Use certified clean seeds and 2–3 year crop rotation.", "प्रमाणित बीज और फसल चक्र अपनाएँ।"),
    "Watermelon___Downy_mildew": ("watermelon", "fungal", "Downy Mildew (Watermelon)", "तरबूज का डाउनी मिल्ड्यू", "Yellow angular spots turning brown/curled with fuzzy greyish underside.", "पीले कोणीय धब्बे जो बाद में भूरे होकर मुड़ते हैं।", "Pseudoperonospora cubensis oomycete favored by dew and humidity.", "ओस व नमी में तेजी से फैलने वाला रोग।", "Water at roots and space vines properly for sunlight drying.", "जड़ पर सिंचाई करें व बेलों में उचित दूरी रखें।", "Consult KVK for approved downy-mildew protectants.", "KVK से अनुमोदित दवा की सलाह लें।", "Avoid evening overhead irrigation.", "शाम को ऊपर से पानी न दें।"),
    "Watermelon___Mosaic_virus": ("watermelon", "viral", "Mosaic Virus (Watermelon)", "तरबूज का मोज़ेक वायरस", "Light/dark green mottled blistering leaves, distortion, and stunted runners.", "पत्तियों पर हल्के-गहरे हरे मोज़ेक धब्बे व सिकुड़न।", "Viral complex (WMV/ZYMV) spread by aphids.", "माहू (एफिड) कीट द्वारा फैलने वाला वायरस।", "Use yellow sticky traps and remove early infected plants.", "पीले चिपचिपे ट्रैप लगाएँ व शुरुआती रोगी पौधे हटाएँ।", "No chemical cures virus; aphid vector management per KVK.", "सीधा इलाज नहीं; माहू रोकथाम हेतु KVK से पूछें।", "Control border weeds and use reflective mulch.", "मेड़ों के खरपतवार हटाएँ व मल्चिंग करें।"),
}

WAVE6D_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6D_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _pref, _ckey, _en, _hi in (
    ("Turmeric", "turmeric", "Turmeric (Haldi)", "हल्दी"),
    ("Pineapple", "pineapple", "Pineapple", "अनानास"),
    ("Onion", "onion", "Onion", "प्याज़"),
    ("Watermelon", "watermelon", "Watermelon", "तरबूज"),
):
    _hk = f"{_pref}___healthy"
    WAVE6D_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6D_DISEASE_PROFILES[_hk] = _healthy(_ckey, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6D_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6D_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
