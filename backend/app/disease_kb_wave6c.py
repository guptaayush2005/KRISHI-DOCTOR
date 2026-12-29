"""Agronomic disease & healthy crop profiles for Wave 6C (5 NEW Crops, 24 classes — CC BY 4.0).

Covers:
- Jute (3 classes — Mendeley 5294gb7b5p)
- Sunflower (5 classes — Mendeley c5mxmfmprt Original only)
- Black Gram / Urad (5 classes — Mendeley zfcv9fmrgv BPLD)
- Tea (6 classes — Mendeley 94fzcdz8gz CS-D Assam, India)
- Coconut (5 disease classes, no healthy class yet — Mendeley gh56wbsnj5)

Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6C_CROP_NAMES: dict[str, dict[str, str]] = {
    "jute": {"en": "Jute", "hi": "जूट / पटसन", "es": "Yute", "fr": "Jute", "ar": "جوت"},
    "sunflower": {"en": "Sunflower", "hi": "सूरजमुखी", "es": "Girasol", "fr": "Tournesol", "ar": "دوار الشمس"},
    "black_gram": {"en": "Black Gram (Urad)", "hi": "उड़द", "es": "Frijol negro (Urad)", "fr": "Haricot mungo noir", "ar": "ماش أسود"},
    "tea": {"en": "Tea", "hi": "चाय", "es": "Té", "fr": "Thé", "ar": "شاي"},
    "coconut": {"en": "Coconut", "hi": "नारियल", "es": "Coco", "fr": "Noix de coco", "ar": "جوز الهند"},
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
        "symptoms": {"en": ["Uniform healthy green foliage without major spots, blight, or curling."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है।"]},
        "causes": {"en": ["Good field hygiene and balanced nutrition."], "hi": ["अच्छी देखभाल और संतुलित पोषण।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular monitoring."], "hi": ["किसी स्प्रे की जरूरत नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy foliage."], "hi": ["स्वस्थ फसल पर अनावश्यक छिड़काव न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, drainage, and weed-free borders."], "hi": ["सही दूरी, जल निकासी और खेत की सफाई बनाए रखें।"]},
        "precautions": {"en": ["Re-scan if spots, yellowing, or wilting appear later."], "hi": ["आगे लक्षण दिखने पर दोबारा जांच करें।"]},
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
    "Jute___Cercospora_leaf_spot": ("jute", "fungal", "Cercospora Leaf Spot (Jute)", "जूट का सर्कोस्पोरा पत्ती धब्बा", "Small circular brownish-grey spots with pale centers on jute leaves.", "जूट की पत्तियों पर गोल भूरे-सलेटी धब्बे।", "Cercospora corchori fungus in humid monsoon weather.", "बरसाती नमी में फैलने वाला फफूंद।", "Collect and destroy fallen infected leaves.", "गिरी संक्रमित पत्तियाँ साफ करें।", "Confirm approved fungicide guidance with KVK.", "KVK से अनुमोदित फफूंदनाशक पूछें।", "Use clean certified seeds and proper drainage.", "स्वस्थ बीज और जल निकासी अपनाएँ।"),
    "Jute___Golden_mosaic": ("jute", "viral", "Golden Mosaic Virus (Jute)", "जूट का सुनहरा मोज़ेक वायरस", "Bright yellow-golden mottled mosaic patches on green leaves.", "हरी पत्तियों पर चमकदार पीले-सुनहरे मोज़ेक धब्बे।", "Viral disease spread by whiteflies.", "सफेद मक्खी द्वारा फैलने वाला वायरस।", "Use yellow sticky traps and remove heavily infected young plants.", "पीले ट्रैप लगाएँ व रोगी पौधे हटाएँ।", "No cure exists for virus; follow KVK vector advice.", "वायरस का इलाज नहीं; कीट नियंत्रण हेतु KVK से सलाह लें।", "Clear border weeds and sow tolerant varieties.", "मेड़ों के खरपतवार हटाएँ।"),
    "Sunflower___Alternaria_leaf_spot": ("sunflower", "fungal", "Alternaria Leaf Spot (Sunflower)", "सूरजमुखी का अल्टरनेरिया धब्बा", "Dark brown circular lesions with concentric rings and yellow halos.", "चक्रदार गहरे भूरे गोल धब्बे व पीला घेरा।", "Alternaria helianthi fungus in warm wet weather.", "गर्म व नम मौसम में फैलने वाला फफूंद।", "Remove crop debris after harvest and rotate with cereals.", "फसल अवशेष हटाएँ व फसल चक्र अपनाएँ।", "Ask KVK for registered fungicide protection.", "KVK से अनुमोदित दवा की पुष्टि करें।", "Avoid excess irrigation and keep proper spacing.", "उचित दूरी और सीमित सिंचाई रखें।"),
    "Sunflower___Downy_mildew": ("sunflower", "fungal", "Downy Mildew (Sunflower)", "सूरजमुखी का डाउनी मिल्ड्यू", "Yellowing along leaf veins with white downy fuzz below; stunted plant.", "नसों के किनारे पीलापन व नीचे सफेद फफूंद; पौधा बौना।", "Plasmopara halstedii oomycete thriving in cool wet soils.", "ठंडी व अधिक नम मिट्टी में सक्रिय रोग।", "Improve field drainage and rogue stunted seedlings.", "जल निकासी सुधारें व बौने पौधे हटाएँ।", "Verify seed treatment / protectants with KVK.", "बीज उपचार हेतु KVK से सलाह लें।", "Rotate crops for 3+ years and choose resistant hybrids.", "लंबे फसल चक्र व प्रतिरोधी किस्में अपनाएँ।"),
    "Sunflower___Powdery_mildew": ("sunflower", "fungal", "Powdery Mildew (Sunflower)", "सूरजमुखी का चूर्णी फफूंदी (पाउडरी मिल्ड्यू)", "White powdery fungal coating across upper leaf surfaces.", "पत्ती की ऊपरी सतह पर सफेद पाउडर जैसा जमाव।", "Golovinomyces cichoracearum favored by warm dry days.", "गर्म व शुष्क दिनों में फैलने वाला फफूंद।", "Ensure airflow and avoid late excessive nitrogen.", "हवा का संचार बढ़ाएँ व अधिक यूरिया न दें।", "Ask KVK for approved sulfur/fungicide sprays if severe.", "गंभीर होने पर KVK से अनुमोदित दवा पूछें।", "Plant tolerant hybrids and destroy residues.", "सहिष्णु किस्में व खेत सफाई रखें।"),
    "Sunflower___Wilted_leaves": ("sunflower", "fungal", "Wilt / Leaf Stress (Sunflower)", "सूरजमुखी का उकठा / मुरझान रोग", "Drooping, yellowing, and drying leaves from soil wilt or moisture stress.", "पत्तियों का पीला पड़कर झुकना व सूखना।", "Soil-borne wilt pathogens or root moisture stress.", "मिट्टी-जनित उकठा या जड़ तनाव।", "Check soil drainage, add Trichoderma compost, remove dead plants.", "जल निकासी जांचें व ट्राइकोडर्मा खाद दें।", "Foliar sprays do not cure root wilt; ask KVK.", "ऊपरी स्प्रे से उकठा ठीक नहीं होता; KVK से मिलें।", "Rotate with cereals and avoid waterlogging.", "जलभराव रोकें और फसल चक्र अपनाएँ।"),
    "Black_gram___Anthracnose": ("black_gram", "fungal", "Anthracnose (Black Gram / Urad)", "उड़द का एन्थ्रेक्नोज रोग", "Dark sunken circular spots on leaves and stems with reddish borders.", "पत्तियों व तनों पर लाल किनारे वाले गहरे धंसे धब्बे।", "Colletotrichum fungus spreading in monsoon rain splash.", "बरसाती बारिश की छींटों से फैलता है।", "Remove heavily infected plants and use clean seeds.", "संक्रमित पौधे हटाएँ व साफ बीज बोएँ।", "Ask KVK for registered fungicide guidance.", "KVK से अनुमोदित दवा की पुष्टि करें।", "Avoid overhead watering and rotate crops.", "फसल चक्र अपनाएँ और जल निकासी सही रखें।"),
    "Black_gram___Leaf_crinkle": ("black_gram", "viral", "Leaf Crinkle Virus (Black Gram)", "उड़द का पत्ती मरोड़ वायरस (ULCV)", "Enlarged, crinkled, puckered dark green leaves and poor flowering.", "पत्तियों का सिकुड़ना, मुड़ना व कम फूल आना।", "Virus transmitted by infected seed and insect vectors.", "संक्रमित बीज व रसचूसक कीटों से फैलता है।", "Rogue out infected plants early and use certified seed.", "रोगी पौधे तुरंत उखाड़ें व प्रमाणित बीज लगाएँ।", "No chemical cures virus; vector control per KVK.", "सीधा इलाज नहीं; कीट नियंत्रण हेतु KVK से पूछें।", "Control aphids/whiteflies and keep borders clean.", "खेत की मेड़ साफ रखें।"),
    "Black_gram___Powdery_mildew": ("black_gram", "fungal", "Powdery Mildew (Black Gram)", "उड़द का पाउडरी मिल्ड्यू", "White flour-like powdery patches spreading across leaves and pods.", "पत्तियों व फलियों पर सफेद आटे जैसा पाउडर।", "Erysiphe polygoni fungus in cool humid late season.", "मौसम के अंत में ठंडी नमी में फैलता है।", "Remove weeds and maintain airflow between rows.", "खरपतवार हटाएँ व हवा का संचार बढ़ाएँ।", "Confirm KVK-approved wettable sulfur/fungicide.", "KVK से अनुमोदित फफूंदनाशक की सलाह लें।", "Sow resistant varieties timely.", "प्रतिरोधी किस्में समय पर बोएँ।"),
    "Black_gram___Yellow_mosaic": ("black_gram", "viral", "Yellow Mosaic Virus (Black Gram)", "उड़द का पीला मोज़ेक वायरस (YMV)", "Scattered bright yellow patches turning entire leaves golden-yellow.", "पत्तियों पर चमकीले पीले धब्बे जो पूरी पत्ती को पीला कर देते हैं।", "Mungbean Yellow Mosaic Virus spread by whiteflies.", "सफेद मक्खी द्वारा फैलने वाला वायरस।", "Use yellow sticky traps and remove early infected plants.", "पीले चिपचिपे ट्रैप लगाएँ व शुरुआती रोगी पौधे हटाएँ।", "No chemical cures virus; ask KVK for whitefly IPM.", "वायरस का इलाज नहीं; सफेद मक्खी हेतु KVK सलाह लें।", "Grow YMV-resistant black gram varieties.", "YMV-रोधी उड़द किस्में चुनें।"),
    "Tea___Blister_blight": ("tea", "fungal", "Blister Blight (Tea)", "चाय का ब्लिस्टर ब्लाइट रोग", "Translucent circular spots becoming swollen white/pink blisters under leaves.", "पत्तियों पर पारदर्शी धब्बे जो नीचे सफेद फफोलों में बदल जाते हैं।", "Exobasidium vexans fungus thriving in cool foggy tea estates.", "ठंडे व कोहरे वाले चाय बागानों में तेजी से फैलता है।", "Thin shade trees slightly to allow sunlight onto bushes.", "छाया पेड़ों की छंटाई कर धूप आने दें।", "Consult tea research board / KVK for approved copper sprays.", "अनुमोदित स्प्रे हेतु KVK/चाय अनुसंधान केंद्र से पूछें।", "Shorten plucking rounds during wet foggy spells.", "गीले मौसम में नियमित तुड़ाई करें।"),
    "Tea___Brown_blight": ("tea", "fungal", "Brown Blight (Tea)", "चाय का भूरा झुलसा (ब्राउन ब्लाइट)", "Large irregular brown scorched patches starting at leaf tips/margins.", "पत्ती के किनारों/नोक से शुरू होने वाले बड़े भूरे झुलसे धब्बे।", "Colletotrichum/Pestalotiopsis fungi under stress/sun scorch.", "तनाव व नमी में फैलने वाला फफूंद।", "Maintain balanced shade and remove severely blighted twigs.", "उचित छाया व संक्रमित टहनियाँ हटाएँ।", "Confirm approved fungicide guidance with tea officer/KVK.", "चाय अधिकारी/KVK से अनुमोदित दवा की पुष्टि करें।", "Avoid plucking wounds during heavy rain.", "भारी बारिश में सावधानी से तुड़ाई करें।"),
    "Tea___Red_rust": ("tea", "fungal", "Red Rust (Tea)", "चाय का लाल रस्ट (शैवाल रोग)", "Circular velvety orange-red raised patches on upper leaf surfaces.", "पत्ती पर मखमली नारंगी-लाल गोल धब्बे।", "Algal pathogen Cephaleuros parasiticus on weak bushes.", "कमजोर पौधों व खराब जल निकासी में फैलने वाला शैवाल रोग।", "Improve drainage, shade balance, and potassium nutrition.", "जल निकासी व पोटाश पोषण सुधारें।", "Ask local tea board/KVK about approved copper treatments.", "स्थानीय KVK से अनुमोदित कॉपर स्प्रे पूछें।", "Keep bushes vigorous with balanced soil pH.", "मिट्टी का pH और खाद संतुलित रखें।"),
    "Tea___Red_spider_mite": ("tea", "pest", "Red Spider Mite (Tea)", "चाय का लाल मकड़ी (रेड स्पाइडर माइट)", "Bronzed reddish-brown dry stippled upper leaves with fine webbing.", "पत्तियों पर तांबे जैसा भूरापन व बारीक जाले।", "Oligonychus coffeae mites flourishing in hot dry dust.", "गर्म व सूखे धूल भरे मौसम में सक्रिय माइट कीट।", "Apply neem-based oil/water jet targeting upper leaves.", "नीम आधारित स्प्रे व पानी की हल्की धार उपयोग करें।", "Confirm approved acaricide rotation with KVK/tea board.", "KVK/टी बोर्ड से अनुमोदित दवा की पुष्टि करें।", "Reduce dust stress along garden roads and weeds.", "सड़क किनारे धूल व खरपतवार नियंत्रित रखें।"),
    "Tea___Tea_mosquito_bug": ("tea", "pest", "Tea Mosquito Bug (Helopeltis)", "चाय मच्छर बग (हेलोपेल्टिस)", "Blackened necrotic puncture spots curving young tender shoots.", "कोमल पत्तियों पर काले धंसे धब्बे और मुड़ी कलियाँ।", "Sucking bug Helopeltis theivora feeding on tender tea flushes.", "कोमल पत्तियों का रस चूसने वाला कीट।", "Remove heavily attacked shoots and encourage natural predators.", "अधिक प्रभावित कलियाँ हटाएँ व मित्र कीट बचाएँ।", "Ask tea officer/KVK before any insecticide spray.", "कीटनाशक से पहले KVK/टी बोर्ड से सलाह लें।", "Maintain clean field borders and proper pruning.", "सफाई व समय पर छंटाई रखें।"),
    "Coconut___Bud_root_dropping": ("coconut", "fungal", "Bud & Root Dropping (Coconut)", "नारियल का कली/जड़ झड़ना रोग", "Yellowing fronds, weakened root anchor, premature button/nut dropping.", "पत्तियों का पीलापन और कच्चे नारियलों/कलियों का झड़ना।", "Nutrient/moisture stress compounded by root-rot fungi.", "जड़ सड़न या पोषक तत्व/नमी की कमी।", "Improve basin drainage and apply organic manure + Trichoderma.", "थाले की जल निकासी सुधारें व ट्राइकोडर्मा खाद दें।", "Confirm soil/root management plan with coconut officer/KVK.", "KVK या नारियल बोर्ड से उपचार की पुष्टि करें।", "Balance boron, potash, and summer irrigation.", "पोटाश, बोरॉन और सिंचाई संतुलित रखें।"),
    "Coconut___Bud_rot": ("coconut", "fungal", "Bud Rot (Coconut)", "नारियल का कली सड़न (बड रॉट)", "Wilting and rotting of the central spindle leaf with foul smell.", "केंद्रीय नई पत्ती का सड़ना और दुर्गंध आना।", "Phytophthora palmivora oomycete in heavy monsoon humidity.", "भारी बारिश में फैलने वाला फफूंद-समान रोग।", "Clean crown debris early and protect crown drainage.", "सिर की सफाई रखें व पानी न रुकने दें।", "Urgently consult KVK/Coconut Board for approved crown treatment.", "तुरंत KVK/नारियल बोर्ड से अनुमोदित उपचार पूछें।", "Practice routine pre-monsoon crown sanitation.", "बारिश से पहले ताज (क्राउन) की सफाई करें।"),
    "Coconut___Gray_leaf_spot": ("coconut", "fungal", "Gray Leaf Spot (Coconut)", "नारियल का भूरा-सलेटी पत्ती धब्बा", "Greyish-brown elongated spots coalescing along older leaflets.", "पुरानी पत्तियों पर सलेटी-भूरे लंबे धब्बे।", "Pestalotiopsis palmarum fungus in humid/nutrient-poor palms.", "कमजोर व नमी वाले पेड़ों में फैलता है।", "Cut and burn badly dried lower fronds; improve NPK balance.", "सूखी निचली पत्तियाँ हटाएँ व संतुलित खाद दें।", "Ask KVK if severe foliar fungicide is warranted.", "गंभीर होने पर KVK से अनुमोदित स्प्रे पूछें।", "Maintain healthy potassium and magnesium levels.", "पोटाश व मैग्नीशियम पोषण संतुलित रखें।"),
    "Coconut___Leaf_rot": ("coconut", "fungal", "Leaf Rot (Coconut)", "नारियल का पत्ती सड़न (लीफ रॉट)", "Blackening, rotting, and tearing of young emerging spear leaflets.", "नई निकलती पत्तियों का काला पड़कर सड़ना व फटना।", "Colletotrichum/Exserohilum fungal complex on weak crowns.", "नमी में नई कोमल पत्तियों को प्रभावित करने वाला फफूंद।", "Remove rotting spear leaf portions carefully to improve airflow.", "सड़े हिस्से सावधानी से साफ करें।", "Consult KVK/Coconut Board for approved fungicide drenching.", "KVK/नारियल बोर्ड से अनुमोदित उपचार लें।", "Ensure balanced soil moisture and micronutrients.", "संतुलित नमी व सूक्ष्म पोषक तत्व दें।"),
    "Coconut___Stem_bleeding": ("coconut", "fungal", "Stem Bleeding (Coconut)", "नारियल का तना रिसाव (स्टेम ब्लीडिंग)", "Dark reddish-brown gummy liquid oozing from vertical trunk cracks.", "तने की दरारों से गहरा लाल-भूरा चिपचिपा रस निकलना।", "Thielaviopsis paradoxa fungus entering trunk wounds.", "तने के घावों से घुसने वाला फफूंद।", "Avoid injuring trunks with sharp tools; apply Trichoderma paste.", "तने को चोट से बचाएँ व ट्राइकोडर्मा पेस्ट हेतु सलाह लें।", "Consult KVK/Coconut Board for approved wound-sealing protocols.", "सही उपचार हेतु तुरंत KVK/नारियल बोर्ड से मिलें।", "Maintain good basin drainage and organic matter.", "थाले की जल निकासी व जैविक खाद बढ़ाएँ।"),
}

WAVE6C_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6C_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _pref, _ckey, _en, _hi in (
    ("Jute", "jute", "Jute", "जूट"),
    ("Sunflower", "sunflower", "Sunflower", "सूरजमुखी"),
    ("Black_gram", "black_gram", "Black Gram (Urad)", "उड़द"),
    ("Tea", "tea", "Tea", "चाय"),
):
    _hk = f"{_pref}___healthy"
    WAVE6C_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6C_DISEASE_PROFILES[_hk] = _healthy(_ckey, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6C_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6C_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen, _nhi, *rest)
