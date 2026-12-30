"""Agronomic disease & healthy crop profiles for Wave 6K (Pearl Millet/Bajra, Black Pepper, Pear — 15 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6K_CROP_NAMES: dict[str, dict[str, str]] = {
    "pearl_millet": {"en": "Pearl Millet (Bajra)", "hi": "बाजरा", "es": "Mijo perla", "fr": "Mil", "ar": "دخن لؤلؤي"},
    "black_pepper": {"en": "Black Pepper (Kali Mirch)", "hi": "काली मिर्च", "es": "Pimienta negra", "fr": "Poivre noir", "ar": "فلفل أسود"},
    "pear": {"en": "Pear (Nashpati)", "hi": "नाशपाती", "es": "Pera", "fr": "Poire", "ar": "كمثرى"},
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
        "symptoms": {"en": ["Uniform green foliage without major spots, mold, or wilting."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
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
    ("Pearl_millet___healthy", "pearl_millet", "Pearl Millet (Bajra)", "बाजरा"),
    ("Black_pepper___healthy", "black_pepper", "Black Pepper (Kali Mirch)", "काली मिर्च"),
    ("Pear___healthy", "pear", "Pear (Nashpati)", "नाशपाती"),
]

_SPECS: dict[str, tuple] = {
    "Pearl_millet___Blast": ("pearl_millet", "fungal", "Blast Disease (Pearl Millet)", "बाजरे का झोंका रोग (ब्लास्ट)", "Diamond-shaped gray-centered lesions with brown margins on leaves.", "पत्तियों पर भूरे किनारे वाले धूसर केंद्र के अंडाकार धब्बे।", "Pyricularia fungus thriving in warm humid rainy periods.", "गर्म व बरसाती नमी में फैलने वाला फफूंद।", "Remove heavily infected crop debris and avoid excess nitrogen fertilizer.", "अधिक यूरिया से बचें व रोगी अवशेष हटाएँ।", "Consult KVK for approved fungicide guidance if spreading fast.", "तेजी से फैलने पर KVK से अनुमोदित दवा पूछें।", "Grow blast-tolerant bajra hybrids.", "प्रतिरोधी बाजरा संकर किस्में चुनें।"),
    "Pearl_millet___Downy_mildew": ("pearl_millet", "fungal", "Downy Mildew / Green Ear (Pearl Millet)", "बाजरे का हरित बाली / डाउनी मिल्ड्यू रोग", "Yellowish streaks along leaf blades with white downy fungal growth underneath.", "पत्तियों पर पीली धारियाँ और निचली सतह पर सफेद फफूंद।", "Seed- and soil-borne pathogen Sclerospora graminicola.", "बीज व मिट्टी से फैलने वाला फफूंद।", "Rogue out infected plants early before spores spread.", "शुरू में ही रोगी पौधे उखाड़कर नष्ट करें।", "Prevent next season using KVK-approved seed treatment.", "अगली बुआई से पहले KVK अनुमोदित बीज उपचार करें।", "Rotate pearl millet with legumes and use certified seed.", "दलहन से फसल चक्र व प्रमाणित बीज अपनाएँ।"),
    "Pearl_millet___Smut": ("pearl_millet", "fungal", "Grain Smut (Pearl Millet)", "बाजरे का कंडुआ रोग (स्मट)", "Individual grains on the earhead replaced by swollen green/black spore sacs.", "बाली के कुछ दाने सूजी हुई काली-हरी थैलियों में बदल जाते हैं।", "Fungus Moesziomyces bullatus infecting florets during humid flowering.", "फूल आने के समय उमस में फैलने वाला फफूंद।", "Bag and remove smutted earheads carefully before they burst.", "फटने से पहले रोगी बालियों को थैली से ढककर हटाएँ।", "Ask KVK for resistant hybrids and approved preventive guidance.", "प्रतिरोधी किस्म व रोकथाम हेतु KVK से मिलें।", "Choose early/smut-tolerant bajra varieties.", "रोग-सहिष्णु किस्में बोएँ।"),
    "Black_pepper___Brown_spot": ("black_pepper", "fungal", "Brown Leaf Spot (Black Pepper)", "काली मिर्च का भूरा पत्ती धब्बा", "Irregular brown necrotic spots with pale yellow halos across vine leaves.", "बेल की पत्तियों पर पीले घेरे वाले भूरे धब्बे।", "Fungal leaf spot favored by shaded damp spice gardens.", "छायादार और नम बागों में फैलने वाला फफूंद।", "Prune shade trees for better light/air and collect fallen leaves.", "उचित धूप-हवा हेतु छँटाई करें व गिरी पत्तियाँ हटाएँ।", "Confirm approved fungicide guidance with KVK / Spices Board.", "KVK / मसाला बोर्ड से अनुमोदित दवा की पुष्टि करें।", "Maintain proper vine spacing and drainage.", "उचित दूरी और जल निकासी बनाए रखें।"),
    "Black_pepper___Leaf_blight": ("black_pepper", "fungal", "Leaf Blight (Black Pepper)", "काली मिर्च का पत्ती झुलसा", "Expanding water-soaked dark blotches turning brittle brown.", "पत्तियों पर तेजी से फैलते काले-भूरे झुलसे धब्बे।", "Fungal blight (e.g., Colletotrichum / Phytophthora) in heavy monsoon.", "तेज बारिश व उमस में फैलने वाला फफूंद।", "Trim blighted runners and ensure zero waterlogging at vine bases.", "रोगी टहनियाँ छांटें व जड़ के पास जलभराव रोकें।", "Consult KVK / Spices Board before applying protectants.", "रोकथाम हेतु KVK/मसाला बोर्ड से सलाह लें।", "Use Trichoderma-enriched compost in soil beds.", "मिट्टी में ट्राइकोडर्मा-युक्त खाद का उपयोग करें।"),
    "Black_pepper___Little_leaf": ("black_pepper", "viral", "Little Leaf / Stunt Disease (Black Pepper)", "काली मिर्च का छोटी पत्ती रोग", "Abnormally small, narrow, pale green clustered leaves on stunted shoots.", "असामान्य रूप से छोटी, पतली व पीली पत्तियों के गुच्छे।", "Viral/phytoplasma complex or nutrient stress spread by sucking vectors.", "वायरस/फायटोप्लाज्मा या रसचूसक कीटों से फैला रोग।", "Do not propagate cuttings from affected vines; rogue severely stunted plants.", "रोगी बेल से कलम न लें व गंभीर पौधे हटाएँ।", "Ask KVK / Spices Board for vector management; confirm nutrient deficiency too.", "कीट व पोषण जांच हेतु KVK से संपर्क करें।", "Always plant certified disease-free rooted cuttings.", "प्रमाणित रोग-मुक्त कलम ही लगाएँ।"),
    "Black_pepper___Pollu_beetle": ("black_pepper", "pest", "Pollu Beetle Damage (Black Pepper)", "काली मिर्च का पोल्लू बीटल कीट", "Chewed feeding holes and dark patches on tender leaves and pepper spikes.", "कोमल पत्तियों व दानों पर छेद और काले निशान।", "Longitarsus nigripennis beetle larvae/adults feeding on foliage/berries.", "पोल्लू बीटल कीट व इसकी सूँड़ी का प्रकोप।", "Regulate overhead shade and try neem-based sprays at mild onset.", "छाया नियंत्रित करें व हल्के प्रकोप में नीम तेल स्प्रे करें।", "Ask KVK / Spices Board for approved insecticide timing.", "KVK / मसाला बोर्ड से अनुमोदित दवा की पुष्टि करें।", "Clear fallen leaves and weed hosts around vine standards.", "बेल के आसपास सफाई रखें।"),
    "Black_pepper___Quick_wilt": ("black_pepper", "fungal", "Quick Wilt / Foot Rot (Black Pepper)", "काली मिर्च का त्वरित उकठा (क्विक विल्ट)", "Sudden drooping, yellowing, and rapid leaf drop during wet monsoon months.", "बरसात में अचानक पत्तियों का पीला पड़कर झड़ना और बेल सूखना।", "Water-mold Phytophthora capsici attacking roots and collar zone.", "जड़ व तने पर हमला करने वाला जल-फफूंद (फाइटोफ्थोरा)।", "Improve soil drainage immediately and avoid injuring collar bark during weeding.", "तुरंत जल निकासी सुधारें व तने को चोट से बचाएँ।", "Consult KVK / Spices Board urgently for approved drenching/management.", "गंभीर रोग है — तुरंत KVK/मसाला बोर्ड से सलाह लें।", "Apply Trichoderma bio-control around root basins before monsoon.", "मानसून से पहले ट्राइकोडर्मा का प्रयोग करें।"),
    "Black_pepper___Slow_wilt": ("black_pepper", "fungal", "Slow Wilt / Yellows (Black Pepper)", "काली मिर्च का धीमा उकठा (स्लो विल्ट)", "Gradual progressive yellowing of foliage, reduced vigor, and dieback over months.", "महीनों में धीरे-धीरे पत्तियों का पीलापन, कमजोरी व सूखना।", "Root nematodes / soil-borne fungi complex (e.g., Radopholus + Fusarium).", "जड़ सूत्रकृमि (निमेटोड) और मिट्टी-जनित फफूंद।", "Add organic mulch, neem cake, and bio-agents around the root basin.", "जड़ के पास नीम खली व जैविक खाद डालें।", "Get root/soil tested via KVK before choosing any chemical drench.", "उपचार से पहले KVK से जड़ व मिट्टी जांच कराएँ।", "Avoid stagnant water and maintain strong organic matter.", "जलभराव रोकें व जैविक कार्बन बढ़ाएँ।"),
    "Black_pepper___Thrips": ("black_pepper", "pest", "Leaf Gall Thrips (Black Pepper)", "काली मिर्च का थ्रिप्स कीट", "Upward curled leaf margins forming pale blistered galls along edges.", "पत्तियों के किनारे ऊपर मुड़कर हल्के फफोले/गांठें बनना।", "Liothrips karnyi sucking sap from young flush leaves.", "नई पत्तियों का रस चूसने वाला थ्रिप्स कीट।", "Use blue/yellow sticky traps and spray neem-based repellent on tender shoots.", "नीले/पीले ट्रैप व नीम तेल स्प्रे का उपयोग करें।", "Consult KVK before applying synthetic insecticides on spice crops.", "मसाला फसल पर दवा से पहले KVK से पूछें।", "Inspect new flushes promptly during dry-to-wet transition.", "नई पत्तियों की नियमित निगरानी रखें।"),
    "Black_pepper___White_spot": ("black_pepper", "fungal", "White Spot / Algal Spot (Black Pepper)", "काली मिर्च का सफेद धब्बा रोग", "Pale whitish-gray rounded spots or powdery flecks on leaf surfaces.", "पत्तियों पर हल्के सफेद या सलेटी गोल धब्बे।", "Fungal/algal spotting encouraged by high moisture and heavy shade.", "अधिक नमी व गहरी छाया में पनपने वाले धब्बे।", "Thin dense overhead shade and clear dropped leaves.", "गहरी छाया कम करें व गिरी पत्तियाँ साफ करें।", "Ask KVK / Spices Board for approved management if spreading.", "फैलने पर KVK/मसाला बोर्ड से अनुमोदित उपाय पूछें।", "Maintain healthy airflow across climbing standards.", "बाग में हवा का प्रवाह बेहतर रखें।"),
    "Pear___diseased": ("pear", "fungal", "Leaf Disease (Pear — General Screening)", "नाशपाती पत्ती रोग (प्रारंभिक जांच)", "Visible spotting, blight, rust, or discoloration detected on the pear leaf.", "नाशपाती की पत्ती पर धब्बे, झुलसन, रतुआ या असामान्य रंग परिवर्तन।", "General diseased-vs-healthy PlantaeK model (specific pathogen subtype not separated yet).", "यह सामान्य रोगग्रस्त-बनाम-स्वस्थ मॉडल है (रोग का सटीक प्रकार अभी अलग नहीं होता)।", "Collect fallen diseased leaves and prune crowded branches for airflow.", "गिरी हुई रोगी पत्तियाँ हटाएँ व हवा के लिए छँटाई करें।", "Show a close-up photo to your local KVK / horticulture officer before selecting any spray.", "दवा चुनने से पहले स्थानीय KVK या उद्यान अधिकारी को दिखाएँ।", "Inspect orchard leaves weekly during spring and monsoon.", "बसंत व बरसात में नियमित निरीक्षण रखें।"),
}

WAVE6K_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6K_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _hk, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6K_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6K_DISEASE_PROFILES[_hk] = _healthy(_ck, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6K_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6K_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
