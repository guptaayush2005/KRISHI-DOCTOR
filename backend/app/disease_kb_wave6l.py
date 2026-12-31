"""Agronomic disease & healthy crop profiles for Wave 6L (Lentil/Masoor, Lettuce, Pomegranate — 15 classes, CC BY 4.0 / Apache-2.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6L_CROP_NAMES: dict[str, dict[str, str]] = {
    "lentil": {"en": "Lentil (Masoor)", "hi": "मसूर", "es": "Lenteja", "fr": "Lentille", "ar": "عدس"},
    "lettuce": {"en": "Lettuce (Salad Patta)", "hi": "लेट्यूस (सलाद पत्ता)", "es": "Lechuga", "fr": "Laitue", "ar": "خس"},
    "pomegranate": {"en": "Pomegranate (Anar)", "hi": "अनार", "es": "Granada", "fr": "Grenade", "ar": "رمان"},
}


def _healthy(crop_key: str, en: str, hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en} sample appears healthy with no clear visible disease or pest lesions.",
            "hi": f"इस फोटो में आपकी {hi} स्वस्थ दिख रही है और किसी बीमारी या कीट के स्पष्ट लक्षण नहीं हैं।",
        },
        "symptoms": {"en": ["Uniform color and clean foliage/fruit surface without major spots, rot, or mold."], "hi": ["पत्तियां/फल सामान्य रूप से साफ़ और स्वस्थ हैं।"]},
        "causes": {"en": ["Good field hygiene, balanced nutrition, and proper drainage."], "hi": ["अच्छी देखभाल, संतुलित पोषण और सही जल निकासी।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy crops."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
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
    ("Lentil___healthy", "lentil", "Lentil (Masoor)", "मसूर"),
    ("Lettuce___healthy", "lettuce", "Lettuce", "लेट्यूस"),
    ("Pomegranate___healthy", "pomegranate", "Pomegranate (Anar)", "अनार"),
]

_SPECS: dict[str, tuple] = {
    "Lentil___Ascochyta_blight": ("lentil", "fungal", "Ascochyta Blight (Lentil)", "मसूर का एस्कोकाइटा झुलसा", "Tan circular leaf lesions with dark margins and tiny black fruiting dots.", "पत्तियों व फलियों पर गहरे किनारे वाले भूरे गोलाकार धब्बे।", "Fungus Ascochyta lentis spread via infected seed and rain splash.", "संक्रमित बीज व बारिश की छींटों से फैलने वाला फफूंद।", "Remove infected debris and practice a 3-year crop rotation.", "रोगी अवशेष हटाएँ व 3 साल का फसल चक्र अपनाएँ।", "Consult KVK for approved seed treatment and fungicide guidance.", "बीज उपचार व दवा हेतु स्थानीय KVK से सलाह लें।", "Sow certified disease-free seed and avoid overhead watering.", "प्रमाणित रोग-मुक्त बीज बोएँ।"),
    "Lentil___Powdery_mildew": ("lentil", "fungal", "Powdery Mildew (Lentil)", "मसूर का चूर्णिल आसिता रोग", "White powdery fungal coating across leaves, stems, and pods.", "पत्तियों व तनों पर सफेद पाउडर जैसी फफूंद।", "Erysiphe fungus favored by dry days and cool humid nights.", "शुष्क दिन व ठंडी नम रातों में तेजी से फैलता है।", "Ensure proper spacing and good sunlight/airflow.", "उचित दूरी रखें ताकि धूप और हवा लगे।", "Ask KVK about sulfur-based or approved fungicide options if spreading.", "फैलने पर KVK से अनुमोदित दवा पूछें।", "Plant tolerant lentil varieties on time.", "सही समय पर प्रतिरोधी किस्में बोएँ।"),
    "Lentil___Rust": ("lentil", "fungal", "Rust (Lentil)", "मसूर का रतुआ रोग (रस्ट)", "Small raised yellow-orange or brown pustules on leaves and stems.", "पत्तियों पर पीले-नारंगी या भूरे उभरे दाने।", "Uromyces viciae-fabae fungus spreading in cool humid weather.", "ठंडी व नम हवा में फैलने वाला फफूंद।", "Remove severely infected residues after harvest.", "कटाई के बाद रोगी अवशेष नष्ट करें।", "Seek KVK guidance for approved protective fungicides.", "रोकथाम हेतु KVK से अनुमोदित दवा की सलाह लें।", "Use resistant masoor cultivars and timely sowing.", "रोग-प्रतिरोधी मसूर किस्में चुनें।"),
    "Lettuce___Bacterial": ("lettuce", "bacterial", "Bacterial Leaf Spot / Soft Rot (Lettuce)", "लेट्यूस जीवाणु पत्ती धब्बा / सड़न", "Water-soaked dark spots or slimy margins on leaves.", "पत्तियों पर पानी से भीगे गहरे धब्बे या किनारों की सड़न।", "Bacteria spreading via splashing water, tools, and wounds.", "पानी की छींटों व गंदे औजारों से फैलने वाला जीवाणु।", "Remove affected outer leaves and switch to drip/base irrigation.", "रोगी पत्तियाँ हटाएँ व ड्रिप सिंचाई करें।", "Confirm with KVK before using any copper-based bactericide.", "दवा से पहले KVK से पुष्टि करें।", "Avoid working in wet lettuce beds and use clean seed.", "गीली फसल में काम से बचें व साफ बीज उपयोग करें।"),
    "Lettuce___Downy_mildew": ("lettuce", "fungal", "Downy Mildew (Lettuce)", "लेट्यूस डाउनी मिल्ड्यू", "Angular yellow patches on upper leaf surface with white downy mold below.", "ऊपर पीले धब्बे व नीचे सफेद फफूंद।", "Oomycete Bremia lactucae thriving in cool, wet, shaded canopies.", "ठंडी, नम और घनी छांव वाली परिस्थितियों में फैलता है।", "Improve airflow and reduce leaf wetness duration.", "पौधों के बीच हवा का संचार बढ़ाएँ।", "Consult local extension officer for approved oomycete fungicides.", "अनुमोदित फफूंदनाशी हेतु KVK से पूछें।", "Grow downy-mildew-resistant lettuce cultivars.", "प्रतिरोधी किस्में उगाएँ।"),
    "Lettuce___Powdery_mildew": ("lettuce", "fungal", "Powdery Mildew (Lettuce)", "लेट्यूस चूर्णिल आसिता", "White dusty patches on upper and lower leaf surfaces.", "पत्तियों पर सफेद पाउडर जैसे धब्बे।", "Golovinomyces fungus thriving in warm days and high humidity.", "उमस और हल्की गर्माहट में फैलने वाला फफूंद।", "Remove heavily coated leaves and avoid overcrowding.", "अधिक प्रभावित पत्तियाँ हटाएँ व भीड़ कम करें।", "Ask KVK for label-approved powdery mildew management.", "लेबल-अनुमोदित उपचार हेतु KVK से मिलें।", "Ensure balanced nitrogen and full sunlight.", "संतुलित खाद और धूप सुनिश्चित करें।"),
    "Lettuce___Septoria_blight": ("lettuce", "fungal", "Septoria Leaf Spot / Blight (Lettuce)", "लेट्यूस सेप्टोरिया झुलसा", "Irregular pale-brown spots with tiny black pycnidia specks.", "पत्तियों पर हल्के भूरे धब्बे जिनमें काले सूक्ष्म बिंदु दिखते हैं।", "Septoria lactucae spread by infected seed and rain splash.", "संक्रमित बीज व बारिश से फैलता है।", "Clear infected crop debris and rotate crops.", "रोगी अवशेष हटाएँ और फसल चक्र अपनाएँ।", "Consult KVK before chemical application.", "छिड़काव से पहले KVK से पूछें।", "Water at soil level in morning hours.", "सुबह जड़ में हल्की सिंचाई करें।"),
    "Lettuce___Viral": ("lettuce", "viral", "Viral Infection (Lettuce)", "लेट्यूस विषाणु रोग (वायरस)", "Mottled yellowing, stunting, or distorted/curled leaves.", "पत्तियों में चितकबरा पीलापन, सिकुड़न या बौनापन।", "Viruses transmitted by aphids or whiteflies.", "एफिड/सफेद मक्खी से फैलने वाला वायरस।", "Uproot infected plants and manage sucking vectors with sticky traps.", "रोगी पौधे हटाएँ और पीले चिपचिपे ट्रैप लगाएँ।", "No cure for viral infections; consult KVK for safe vector management.", "वायरस का सीधा इलाज नहीं — कीट नियंत्रण हेतु KVK से पूछें।", "Use insect-proof net houses and virus-tested seeds.", "कीट-रोधी जाली और प्रमाणित बीज अपनाएँ।"),
    "Pomegranate___Alternaria_fruit_spot": ("pomegranate", "fungal", "Alternaria Fruit Spot / Heart Rot (Pomegranate)", "अनार का अल्टरनेरिया फल धब्बा", "Circular dark-brown to black spots on pomegranate rind.", "अनार के छिलके पर गोल गहरे भूरे-काले धब्बे।", "Alternaria alternata fungus active in warm humid periods.", "गर्म व नम मौसम में फैलने वाला फफूंद।", "Prune dead twigs and remove fallen infected fruits promptly.", "सूखी टहनियाँ व गिरे फल तुरंत हटाएँ।", "Verify approved fungicide schedules with your KVK/horticulture officer.", "उद्यान विशेषज्ञ/KVK से अनुमोदित फफूंदनाशी पूछें।", "Ensure good orchard sanitation and airflow.", "बाग की सफाई और हवा की आवाजाही रखें।"),
    "Pomegranate___Anthracnose": ("pomegranate", "fungal", "Anthracnose (Pomegranate)", "अनार का एन्थ्रेक्नोज़ रोग", "Dark sunken lesions on fruit rind that can merge in humid weather.", "फलों पर धंसे हुए गहरे धब्बे जो उमस में बढ़ते हैं।", "Colletotrichum fungus favored by rain and high humidity.", "बरसात व अधिक नमी में तेजी से फैलता है।", "Collect and destroy fallen mummified fruits; prune crowded branches.", "सड़े फल नष्ट करें व घनी शाखाओं की छंटाई करें।", "Follow KVK/ICAR-NRCP recommended approved sprays only.", "ICAR-NRCP/KVK सुझाए अनुमोदित उपचार अपनाएँ।", "Avoid overhead irrigation and maintain canopy ventilation.", "ऊपर से सिंचाई से बचें व छतरी खुली रखें।"),
    "Pomegranate___Bacterial_blight": ("pomegranate", "bacterial", "Bacterial Blight / Telya (Pomegranate)", "अनार का जीवाणु झुलसा (तेल्या रोग)", "Dark oily water-soaked spots on fruits that crack into L/Y-shaped splits.", "फलों पर काले तैलीय धब्बे और दरारें (L/Y आकार)।", "Xanthomonas axonopodis pv. punicae spread by rain splash & pruning tools.", "बारिश व बिना कीटाणुनाशक छंटाई औजारों से फैलता है।", "Sanitize pruning shears between trees and destroy severely blighted fruits.", "हर पेड़ के बाद औजार साफ करें व रोगी फल नष्ट करें।", "Strict KVK/NRCP guidance required — avoid unverified antibiotic misuse.", "KVK/NRCP की सलाह लें; बिना सलाह एंटीबायोटिक न डालें।", "Use clean disease-free planting material and windbreaks.", "रोग-मुक्त पौधे व बाड़ का उपयोग करें।"),
    "Pomegranate___Cercospora_fruit_spot": ("pomegranate", "fungal", "Cercospora Fruit Spot (Pomegranate)", "अनार का सर्कोस्पोरा फल धब्बा", "Small irregular dark-brown/black spots scattered across the rind.", "फल के छिलके पर छोटे गहरे भूरे-काले अनियमित धब्बे।", "Cercospora fungus thriving during rainy humid spells.", "बरसाती और नम मौसम में फैलने वाला फफूंद।", "Prune diseased twigs and remove fallen debris under canopy.", "रोगी टहनियाँ व गिरी पत्तियाँ साफ करें।", "Consult horticulture officer/KVK for approved preventive sprays.", "रोकथाम हेतु KVK/उद्यान अधिकारी से सलाह लें।", "Maintain orchard drainage and balanced potassium nutrition.", "जल निकासी व संतुलित पोटाश रखें।"),
}

WAVE6L_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6L_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _k, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6L_DISEASE_NAMES[_k] = {"en": f"Healthy ({_en})", "hi": f"स्वस्थ ({_hi})"}
    WAVE6L_DISEASE_PROFILES[_k] = _healthy(_ck, _en, _hi)

for _k, _args in _SPECS.items():
    WAVE6L_DISEASE_NAMES[_k] = {"en": _args[2], "hi": _args[3]}
    WAVE6L_DISEASE_PROFILES[_k] = _dis(*_args)
