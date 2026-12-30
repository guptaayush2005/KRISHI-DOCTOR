"""Agronomic disease & healthy crop profiles for Wave 6H (Peas / Matar, Litchi — 15 classes, CC BY 4.0).

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6H_CROP_NAMES: dict[str, dict[str, str]] = {
    "peas": {"en": "Peas (Matar)", "hi": "मटर", "es": "Guisantes", "fr": "Pois", "ar": "بازلاء"},
    "litchi": {"en": "Litchi (Lychee)", "hi": "लीची", "es": "Lichi", "fr": "Litchi", "ar": "ليتشي"},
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
        "symptoms": {"en": ["Uniform green foliage without major spots, mold, or curling."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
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
    ("Peas___healthy", "peas", "Peas (Matar)", "मटर"),
    ("Litchi___healthy", "litchi", "Litchi (Lychee)", "लीची"),
]

_SPECS: dict[str, tuple] = {
    "Peas___Anthracnose": ("peas", "fungal", "Anthracnose (Peas)", "मटर का एन्थ्रेक्नोज रोग", "Sunken dark brown spots on leaves, stems, and pods with reddish margins.", "पत्तियों, तनों व फलियों पर धंसे हुए लाल-भूरे धब्बे।", "Colletotrichum pisi fungus favored by cool wet weather.", "ठंडे व गीले मौसम में फैलने वाला फफूंद।", "Remove infected vines after harvest and rotate crops.", "कटाई के बाद रोगी बेल नष्ट करें व फसल चक्र अपनाएँ।", "Ask KVK for approved fungicide protectants.", "KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Use certified disease-free pea seed.", "प्रमाणित रोग-मुक्त बीज ही बोएँ।"),
    "Peas___Ascochyta_blight": ("peas", "fungal", "Ascochyta Blight (Peas)", "मटर का एस्कोकाइटा झुलसा रोग", "Purplish-brown irregular spots on lower leaves and dark streaks along stems.", "निचली पत्तियों पर बैंगनी-भूरे धब्बे और तने पर काली धारियाँ।", "Seed- and stubble-borne fungal complex favored by rain.", "बीज व अवशेषों से बारिश में फैलने वाला फफूंद।", "Rotate away from peas for 3+ years and bury infected stubble.", "3 साल तक फसल चक्र अपनाएँ व अवशेष मिट्टी में दबाएँ।", "Consult KVK for approved seed treatment / foliar sprays.", "KVK से बीज उपचार व स्प्रे मार्गदर्शन लें।", "Ensure proper row spacing for airflow.", "हवा के प्रवाह हेतु उचित दूरी रखें।"),
    "Peas___Botrytis_blight": ("peas", "fungal", "Botrytis Gray Mold (Peas)", "मटर का बोट्रायटिस सलेटी फफूंद", "Water-soaked lesions turning soft gray with fuzzy fungal growth.", "गीले धब्बों पर मुलायम सलेटी रंग की फफूंद।", "Botrytis cinerea fungus thriving in cool humid dense canopies.", "घनी फसल, ठंड व अधिक नमी में फैलने वाला फफूंद।", "Avoid excess irrigation and improve canopy aeration.", "अधिक सिंचाई से बचें व हवा का संचार बढ़ाएँ।", "Ask KVK for approved management if blossoms/pods rot.", "फूल/फली सड़न पर KVK से सलाह लें।", "Space plants properly and keep weeds down.", "खरपतवार नियंत्रित रखें व उचित दूरी रखें।"),
    "Peas___Fusarium_wilt": ("peas", "fungal", "Fusarium Wilt (Peas)", "मटर का उकठा रोग (फ्यूजेरियम विल्ट)", "Lower leaves turn yellow and curl downward; entire plant droops and wilts.", "निचली पत्तियों का पीला होकर मुड़ना और पूरा पौधा मुरझाना।", "Soil-borne fungus Fusarium oxysporum f. sp. pisi.", "मिट्टी-जनित उकठा फफूंद।", "Uproot wilted plants and solarize/rotate infected plots.", "मुरझाए पौधे हटाएँ व लंबा फसल चक्र अपनाएँ।", "Soil-borne wilt is poorly cured by foliar sprays; consult KVK for resistant cultivars.", "छिड़काव से लाभ सीमित होता है, प्रतिरोधी किस्म हेतु KVK से मिलें।", "Plant wilt-resistant pea varieties and ensure drainage.", "प्रतिरोधी किस्में बोएँ व जल निकासी सुधारें।"),
    "Peas___Leaf_roll_virus": ("peas", "viral", "Pea Leaf Roll Virus", "मटर का पत्ता मरोड़ वायरस", "Upward leaf rolling, yellowing of upper leaves, and stunted plants.", "ऊपरी पत्तियों का ऊपर मुड़ना, पीलापन और पौधा बौना रहना।", "Virus transmitted primarily by pea aphids.", "एफिड (माहू) कीट द्वारा फैलने वाला वायरस।", "Control aphids early with neem sprays and rogue infected plants.", "माहू नियंत्रण हेतु नीम स्प्रे व रोगी पौधे हटाएँ।", "Ask KVK about aphid-vector control; viruses have no direct cure.", "वायरस का सीधा इलाज नहीं है; KVK से माहू नियंत्रण पूछें।", "Remove weed hosts and sow at recommended time.", "मेड़ों के खरपतवार साफ रखें व समय पर बुआई करें।"),
    "Peas___Pod_borer": ("peas", "pest", "Pod Borer Damage (Peas)", "मटर का फली छेदक कीट", "Small round holes bored into developing pods with frass or larvae inside.", "फलियों में गोल छेद और अंदर इल्ली या मल के निशान।", "Helicoverpa / Etiella pod-boring caterpillars.", "मटर की फली छेदने वाली इल्लियाँ।", "Use pheromone traps and hand-pick damaged pods; consider neem-based repellents.", "फेरोमोन ट्रैप व नीम तेल आधारित स्प्रे अपनाएँ।", "Ask KVK for approved threshold-based insecticide guidance.", "अधिक नुकसान पर KVK से अनुमोदित दवा पूछें।", "Scout pods weekly once flowering starts.", "फूल आने के बाद हर हफ्ते फलियों की जांच करें।"),
    "Peas___Powdery_mildew": ("peas", "fungal", "Powdery Mildew (Peas)", "मटर का चूर्णिल आसिता (सफेद चूर्ण)", "White talcum-like powdery fungal patches covering leaves, stems, and pods.", "पत्तियों, तनों व फलियों पर सफेद आटे जैसा पाउडर।", "Erysiphe pisi fungus favored by warm dry days and cool dewy nights.", "गर्म दिन व ओस वाली ठंडी रातों में तेजी से फैलता है।", "Remove badly coated debris and avoid dense late-sown stands.", "देरी से बुआई से बचें व रोगी अवशेष हटाएँ।", "Ask KVK for approved sulfur/fungicide options if spreading fast.", "तेजी से फैलने पर KVK से अनुमोदित फफूंदनाशक पूछें।", "Grow powdery-mildew resistant pea varieties.", "रोग-रोधी मटर किस्में चुनें।"),
    "Peas___Stem_rot": ("peas", "fungal", "Stem Rot (Peas)", "मटर का तना सड़न रोग", "Water-soaked brownish rotting near the soil line, sometimes with white cottony mold.", "जमीन के पास तने पर भूरा गीला सड़न या सफेद रूई जैसी फफूंद।", "Soil-borne Sclerotinia / Rhizoctonia fungi in wet soils.", "अधिक नमी वाली मिट्टी में पनपने वाले फफूंद।", "Improve drainage and remove dead rotting plants carefully.", "जल निकासी सुधारें व सड़े पौधे सावधानी से हटाएँ।", "Consult KVK for crop rotation and approved biological/seed care.", "बीज उपचार व फसल चक्र हेतु KVK से संपर्क करें।", "Avoid over-watering and rotate with cereals.", "अनाज वाली फसलों से चक्र अपनाएँ।"),
    "Litchi___Anthrax": ("litchi", "fungal", "Anthracnose / Anthrax Spot (Litchi)", "लीची का एन्थ्रेक्नोज (काला धब्बा) रोग", "Dark sunken brown-black blotches on litchi leaves that dry out at edges.", "लीची की पत्तियों पर गहरे धंसे हुए भूरे-काले धब्बे।", "Colletotrichum fungus favored by warm humid orchard air.", "गर्म व उमस भरे बाग में फैलने वाला फफूंद।", "Prune dead twigs, collect fallen diseased leaves, and improve airflow.", "सूखी टहनियाँ व गिरी रोगी पत्तियाँ हटाएँ।", "Confirm approved orchard fungicide guidance with KVK.", "KVK/उद्यान अधिकारी से अनुमोदित दवा की पुष्टि करें।", "Keep canopy open via timely post-harvest pruning.", "फल तुड़ाई के बाद उचित छँटाई करें।"),
    "Litchi___Curly_leaf": ("litchi", "pest", "Curly Leaf / Erinose Mite Stress (Litchi)", "लीची का पत्ता मरोड़ / माइट रोग", "Twisted, curled, puckered leaves with thickened or distorted margins.", "पत्तियों का मुड़ना, सिकुड़ना और किनारे मोटे होना।", "Litchi erinose mites, sucking insects, or viral stress.", "एरिनोज माइट, रसचूसक कीट या वायरल तनाव।", "Prune severely curled shoots and destroy them outside the orchard.", "गंभीर रूप से मुड़ी टहनियाँ काटकर नष्ट करें।", "Ask KVK/horticulture officer before applying miticides.", "माइटनाशक से पहले KVK से पुष्टि करें।", "Inspect new flushes closely right after harvest.", "नई कोंपलों की नियमित जांच करें।"),
    "Litchi___Dried_leaf": ("litchi", "abiotic", "Leaf Scorch / Dried Leaf (Litchi)", "लीची में पत्ती झुलसन / सूखना", "Dry brittle brown margins or widespread scorching across leaf blades.", "पत्तियों के किनारे सूखे, भूरे और भुरभुरे हो जाना।", "Heat stress, moisture deficit, wind scorch, or possible blight/deficiency.", "तेज गर्मी, पानी की कमी, लू या पोषण की कमी।", "Mulch the tree basin and maintain uniform irrigation in hot winds.", "पेड़ के थाले में मल्चिंग करें व संतुलित सिंचाई दें।", "Rule out soil deficiency with a Soil Health Card before spraying.", "स्प्रे से पहले मिट्टी जांच व KVK सलाह लें।", "Provide windbreaks for young litchi trees.", "नए पौधों को लू से बचाएँ।"),
    "Litchi___Insect_hole": ("litchi", "pest", "Insect Feeding Holes (Litchi)", "लीची की पत्ती में कीट छेद", "Irregular chewed holes, ragged leaf edges, or shot-holes from feeding insects.", "पत्तियों पर कटे किनारे व गोल-टेढ़े छेद।", "Leaf-eating beetles, weevils, or caterpillars on tender flushes.", "भृंग, घुन या इल्लियों द्वारा नई पत्तियों को खाना।", "Monitor new flushes in evening; use neem-based repellent when mild.", "नई कोंपलों की निगरानी व हल्के प्रकोप में नीम तेल स्प्रे करें।", "Consult KVK before chemical sprays if heavy defoliation occurs.", "अधिक नुकसान पर KVK से अनुमोदित दवा पूछें।", "Keep orchard floor clean between tree rows.", "बाग की सफाई बनाए रखें।"),
    "Litchi___Yellow_mosaic_virus": ("litchi", "viral", "Yellow Mosaic / Chlorotic Mottling (Litchi)", "लीची का पीला मोज़ेक / चित्तीदार पीलापन", "Bright yellow mottled patches contrasting against dark green leaf tissue.", "हरी पत्ती पर गहरे पीले चित्तीदार धब्बे।", "Possible viral infection or micronutrient chlorosis/vector spread.", "संभावित वायरल संक्रमण, रसचूसक कीट या सूक्ष्म तत्व कमी।", "Remove badly affected twigs early and monitor insect vectors.", "प्रभावित टहनियाँ हटाएँ व कीटों पर नजर रखें।", "Confirm whether viral vs micronutrient via local KVK before treatment.", "वायरस बनाम पोषण कमी की पुष्टि KVK से कराएँ।", "Use clean certified grafts/planting material.", "प्रमाणित स्वस्थ पौध सामग्री ही लगाएँ।"),
}

WAVE6H_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6H_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _hk, _ck, _en, _hi in _HEALTHY_SPECS:
    WAVE6H_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6H_DISEASE_PROFILES[_hk] = _healthy(_ck, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6H_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6H_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
