"""Agronomic disease & healthy crop profiles for Wave 6B (11 Indian Vegetables, 40 classes).

Trained strictly on MD5-deduplicated, un-augmented VegHealth14 (Mendeley c93cpkfb5p, CC BY 4.0).
Potato, Tomato (covered by v3.0) and Snake Gourd (outside 77-crop catalog) are excluded.
Pesticide notes cite safe practices / active ingredients ONLY — never invents dosages.
"""

from typing import Any

WAVE6B_CROP_NAMES: dict[str, dict[str, str]] = {
    "beans": {"en": "Common Beans", "hi": "सेम / बीन्स", "es": "Judía / Frijol", "fr": "Haricot", "ar": "فاصوليا"},
    "bitter_gourd": {"en": "Bitter Gourd (Karela)", "hi": "करेला", "es": "Melón amargo", "fr": "Margose", "ar": "قرع مر"},
    "bottle_gourd": {"en": "Bottle Gourd (Lauki)", "hi": "लौकी", "es": "Calabaza de peregrino", "fr": "Gourde", "ar": "قرع زجاجي"},
    "brinjal": {"en": "Brinjal / Eggplant", "hi": "बैंगन", "es": "Berenjena", "fr": "Aubergine", "ar": "باذنجان"},
    "cabbage": {"en": "Cabbage", "hi": "पत्तागोभी", "es": "Repollo", "fr": "Chou", "ar": "ملفوف"},
    "cauliflower": {"en": "Cauliflower", "hi": "फूलगोभी", "es": "Coliflor", "fr": "Chou-fleur", "ar": "قرنبيط"},
    "cucumber": {"en": "Cucumber", "hi": "खीरा", "es": "Pepino", "fr": "Concombre", "ar": "خيار"},
    "green_chilli": {"en": "Green Chilli", "hi": "हरी मिर्च", "es": "Chile verde", "fr": "Piment vert", "ar": "فلفل أخضر"},
    "okra": {"en": "Okra (Bhindi)", "hi": "भिंडी", "es": "Quimbombó / Okra", "fr": "Gombo", "ar": "بامية"},
    "radish": {"en": "Radish", "hi": "मूली", "es": "Rábano", "fr": "Radis", "ar": "فجل"},
    "ridge_gourd": {"en": "Ridge Gourd (Turai)", "hi": "तोरई", "es": "Luffa", "fr": "Luffa", "ar": "لوف"},
}

WAVE6B_PREFIX_TO_CROP: dict[str, str] = {
    "Beans": "beans",
    "Bitter_gourd": "bitter_gourd",
    "Bottle_gourd": "bottle_gourd",
    "Brinjal": "brinjal",
    "Cabbage": "cabbage",
    "Cauliflower": "cauliflower",
    "Cucumber": "cucumber",
    "Green_chilli": "green_chilli",
    "Okra": "okra",
    "Radish": "radish",
    "Ridge_gourd": "ridge_gourd",
}

def _healthy(crop_key: str, en: str, hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en} leaf appears healthy with no clear disease or pest lesions.",
            "hi": f"इस फोटो में आपकी {hi} की पत्ती स्वस्थ दिख रही है और किसी बीमारी या कीट के स्पष्ट लक्षण नहीं हैं।",
        },
        "symptoms": {"en": ["Uniform green color with intact leaf edges and no major spots or curling."], "hi": ["पत्ती सामान्य रूप से हरी व साफ़ है, धब्बे या सिकुड़न नहीं दिख रही।"]},
        "causes": {"en": ["Balanced crop care, drainage, and field sanitation."], "hi": ["संतुलित देखभाल, जल निकासी और खेत की सफाई।"]},
        "organic_treatments": {"en": ["No spray needed. Continue regular field scouting."], "hi": ["किसी छिड़काव की आवश्यकता नहीं है। नियमित निगरानी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides on healthy plants."], "hi": ["स्वस्थ फसल पर अनावश्यक रासायनिक स्प्रे न करें।"]},
        "prevention": {"en": ["Maintain proper spacing, root-level watering, and weed-free borders."], "hi": ["उचित दूरी, जड़ के पास सिंचाई और खरपतवार नियंत्रण बनाए रखें।"]},
        "precautions": {"en": ["Re-scan if spots, yellowing, or insect damage appears later."], "hi": ["आगे किसी पत्ती पर धब्बे, पीलापन या कीट क्षति दिखे तो दोबारा जांच करें।"]},
    }

def _dis(crop_key: str, cat: str, s_en: str, s_hi: str, sym_en: str, sym_hi: str, cause_en: str, cause_hi: str, org_en: str, org_hi: str, chem_en: str, chem_hi: str, prev_en: str, prev_hi: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": cat,
        "is_healthy": False,
        "summary": {"en": s_en, "hi": s_hi},
        "symptoms": {"en": [sym_en], "hi": [sym_hi]},
        "causes": {"en": [cause_en], "hi": [cause_hi]},
        "organic_treatments": {"en": [org_en], "hi": [org_hi]},
        "chemical_treatments": {"en": [chem_en], "hi": [chem_hi]},
        "prevention": {"en": [prev_en], "hi": [prev_hi]},
        "precautions": {
            "en": ["Confirm with your local KVK or agriculture officer before spraying and follow approved product labels."],
            "hi": ["छिड़काव से पहले स्थानीय KVK या कृषि अधिकारी से पुष्टि करें और पैकेट लेबल के निर्देश मानें।"],
        },
    }

_SPECS: dict[str, tuple] = {
    "Beans___Angular_leaf_spot": ("beans", "fungal", "Angular Leaf Spot (Beans)", "सेम का कोणीय पत्ती धब्बा", "Angular brown-grey spots bounded by veins causing early leaf drop.", "नसों के बीच कोणीय भूरे-सलेटी धब्बे और पत्तियों का झड़ना।", "Pseudocercospora griseola fungus in warm humid weather.", "गर्म व नमी भरे मौसम में फैलने वाला फफूंद।", "Remove infected leaves and improve airflow.", "संक्रमित पत्तियाँ हटाएँ और हवा का संचार बढ़ाएँ।", "Ask KVK for registered fungicide guidance (e.g., copper/mancozeb).", "KVK से अनुमोदित फफूंदनाशक की पुष्टि करें।", "Use clean seed and 2–3 year crop rotation.", "स्वस्थ बीज और फसल चक्र अपनाएँ।"),
    "Beans___Rust": ("beans", "fungal", "Bean Rust", "सेम का रतुआ रोग", "Small reddish-brown powdery pustules on leaf undersides.", "पत्ती की निचली सतह पर लाल-भूरे पाउडर जैसे फफोले।", "Uromyces appendiculatus fungus favored by cool wet nights.", "ठंडी व नम रातों में फैलने वाला रतुआ फफूंद।", "Avoid overhead watering and excess nitrogen.", "ऊपर से सिंचाई और अधिक यूरिया से बचें।", "Confirm approved rust fungicides with KVK if spreading.", "फैलाव रोकने हेतु KVK से अनुमोदित दवा पूछें।", "Grow rust-tolerant bean cultivars and clear debris.", "प्रतिरोधी किस्में और खेत की सफाई अपनाएँ।"),
    "Bitter_gourd___Downy_mildew": ("bitter_gourd", "fungal", "Downy Mildew (Bitter Gourd)", "करेले का डाउनी मिल्ड्यू", "Angular pale yellow patches on upper leaf with greyish fuzz underneath.", "ऊपर कोणीय पीले धब्बे व नीचे हल्की भूरे-सफेद फफूंद।", "Oomycete Pseudoperonospora cubensis in humid dew/rain.", "ओस व बरसाती नमी में तेजी से फैलता है।", "Stake vines well and water at soil level.", "बेलों को मचान पर चढ़ाएँ और जड़ में पानी दें।", "Ask KVK for approved oomycete fungicides if severe.", "गंभीर होने पर KVK से अनुमोदित दवा लें।", "Space vines properly for morning sun drying.", "बेलों में उचित दूरी रखें।"),
    "Bitter_gourd___Jassid_damage": ("bitter_gourd", "pest", "Jassid Damage (Bitter Gourd)", "करेले में जैसिड (हरा तेला) क्षति", "Yellowing leaf margins curling downward (hopperburn).", "पत्ती के किनारों का पीला पड़कर नीचे मुड़ना।", "Sucking leafhopper pests feeding on leaf sap.", "रसचूसक हरा तेला कीट।", "Use yellow sticky traps and neem-oil spray.", "पीले चिपचिपे ट्रैप व नीम तेल स्प्रे करें।", "Confirm KVK-approved sucking-pest treatment only if threshold exceeded.", "केवल गंभीर प्रकोप पर KVK से सलाह लें।", "Keep field borders free from weeds.", "मेड़ों पर खरपतवार न रहने दें।"),
    "Bitter_gourd___Leaf_spot": ("bitter_gourd", "fungal", "Leaf Spot (Bitter Gourd)", "करेले का पत्ती धब्बा रोग", "Circular tan-to-brown spots coalescing into dry patches.", "पत्तियों पर गोल भूरे धब्बे जो बाद में सूखते हैं।", "Fungal Cercospora/Alternaria leaf spot under humidity.", "नमी भरे मौसम में फैलने वाला फफूंद।", "Prune badly affected older leaves.", "संक्रमित पुरानी पत्तियाँ हटाएँ।", "Ask KVK before applying copper/mancozeb protectants.", "स्प्रे से पहले KVK से पुष्टि करें।", "Practice crop rotation and clean field debris.", "फसल चक्र व सफाई अपनाएँ।"),
    "Bottle_gourd___Anthracnose": ("bottle_gourd", "fungal", "Anthracnose (Bottle Gourd)", "लौकी का एन्थ्रेक्नोज रोग", "Irregular dark brown/black sunken spots on leaves and stems.", "पत्तियों और तनों पर गहरे भूरे-काले धंसे धब्बे।", "Colletotrichum fungus spread by rain splash.", "बारिश की छींटों से फैलने वाला फफूंद।", "Remove infected vines/leaves and avoid wet handling.", "संक्रमित पत्तियाँ हटाएँ व भीगे खेत में काम न करें।", "Confirm approved fungicides with KVK officer.", "KVK अधिकारी से अनुमोदित दवा की सलाह लें।", "Use certified clean seeds and trellising.", "प्रमाणित बीज और मचान विधि अपनाएँ।"),
    "Bottle_gourd___Downy_mildew": ("bottle_gourd", "fungal", "Downy Mildew (Bottle Gourd)", "लौकी का डाउनी मिल्ड्यू", "Yellow angular spots bounded by veins with fuzzy underside.", "नसों के बीच पीले कोणीय धब्बे व निचली सतह पर रुई जैसा जमाव।", "Pseudoperonospora cubensis oomycete in cool damp weather.", "ठंडे व नम मौसम में तेजी से फैलता है।", "Improve canopy ventilation with staking.", "मचान से हवा व धूप का संचार बढ़ाएँ।", "Ask KVK for registered downy-mildew protectants.", "KVK से अनुमोदित दवा की पुष्टि करें।", "Avoid evening overhead irrigation.", "शाम को ऊपर से सिंचाई न करें।"),
    "Brinjal___Leaf_spot": ("brinjal", "fungal", "Leaf Spot (Brinjal)", "बैंगन का पत्ती धब्बा रोग", "Circular greyish-brown spots with dark concentric borders.", "पत्तियों पर गोल सलेटी-भूरे गहरे किनारे वाले धब्बे।", "Cercospora/Alternaria fungus favored by warm humidity.", "गर्म व नम मौसम में फैलने वाला फफूंद।", "Remove lower infected leaves and mulch soil.", "निचली संक्रमित पत्तियाँ हटाएँ व मल्चिंग करें।", "Consult KVK about approved foliar fungicides.", "अनुमोदित फफूंदनाशक हेतु KVK से सलाह लें।", "Rotate brinjal with non-solanaceous crops.", "टमाटर/आलू के बजाय अन्य फसल से चक्र अपनाएँ।"),
    "Brinjal___Mosaic_virus": ("brinjal", "viral", "Mosaic Virus (Brinjal)", "बैंगन का मोज़ेक वायरस", "Light/dark green mottled leaves with puckering and stunted growth.", "पत्तियों पर हल्के-गहरे हरे धब्बे, सिकुड़न व छोटा पौधा।", "Virus spread by aphids/whiteflies and infected tools.", "माहू/सफेद मक्खी व संक्रमित औजारों से फैलता है।", "Rogue out infected plants early and use yellow sticky traps.", "संक्रमित पौधे उखाड़ें व पीले ट्रैप लगाएँ।", "No chemical cures viral infection; manage vectors per KVK.", "वायरस का सीधा इलाज नहीं; कीट नियंत्रण हेतु KVK सलाह लें।", "Raise seedlings under insect-proof net house.", "कीट-रोधी नेट हाउस में नर्सरी तैयार करें।"),
    "Brinjal___White_mold": ("brinjal", "fungal", "White Mold (Brinjal)", "बैंगन का सफेद सड़न (व्हाइट मोल्ड)", "Water-soaked lesions covered with fluffy white cottony mold.", "पत्तियों/तनों पर पानी जैसे धब्बे व सफेद रुई जैसी फफूंद।", "Sclerotinia fungus thriving in cool damp shaded soils.", "ठंडी व अधिक नमी वाली मिट्टी में सक्रिय फफूंद।", "Improve drainage and apply Trichoderma to soil.", "जल निकासी सुधारें व ट्राइकोडर्मा का प्रयोग करें।", "Consult KVK for approved white-mold fungicides if severe.", "KVK से अनुमोदित फफूंदनाशक पूछें।", "Deep-plow residues and avoid overly dense spacing.", "घनी रोपाई से बचें व फसल अवशेष नष्ट करें।"),
    "Brinjal___Wilt": ("brinjal", "bacterial", "Wilt Disease (Brinjal)", "बैंगन का उकठा रोग (विल्ट)", "Sudden drooping and wilting of green foliage in warm weather.", "हरी पत्तियों का अचानक मुरझाना और पौधा सूखना।", "Soil-borne fungal/bacterial wilt complex entering roots.", "मिट्टी और जड़ों से फैलने वाला उकठा रोग।", "Improve drainage, apply Trichoderma compost, remove wilted plants.", "जल निकासी सुधारें, ट्राइकोडर्मा दें व सूखे पौधे हटाएँ।", "No curative foliar spray; verify soil/root treatment with KVK.", "ऊपरी स्प्रे से ठीक नहीं होता; KVK से मार्गदर्शन लें।", "Rotate with cereals/marigold and sow wilt-tolerant hybrids.", "अनाज/गेंदा फसल चक्र व प्रतिरोधी किस्में अपनाएँ।"),
    "Cabbage___Alternaria_spot": ("cabbage", "fungal", "Alternaria Leaf Spot (Cabbage)", "पत्तागोभी का अल्टरनेरिया धब्बा", "Dark brown-black circular spots with target-like concentric rings.", "पत्तियों पर काले-भूरे गोल चक्रदार धब्बे।", "Alternaria brassicae fungus in cool wet weather.", "ठंडे व नम मौसम में फैलने वाला फफूंद।", "Remove infected outer wrapper leaves promptly.", "बाहरी संक्रमित पत्तियाँ तुरंत हटाएँ।", "Ask KVK for registered brassica fungicide guidance.", "KVK से अनुमोदित फफूंदनाशक पूछें।", "Use clean seed and 3-year non-brassica rotation.", "साफ बीज और फसल चक्र अपनाएँ।"),
    "Cabbage___Black_rot": ("cabbage", "bacterial", "Black Rot (Cabbage)", "पत्तागोभी का काला सड़न (ब्लैक रॉट)", "V-shaped yellow lesions from leaf edges with blackened veins.", "पत्ती के किनारों से V-आकार का पीलापन व काली नसें।", "Xanthomonas campestris pv. campestris bacterium.", "संक्रमित बीज व बारिश से फैलने वाला जीवाणु।", "Remove infected plants and sanitize cutting tools.", "संक्रमित पौधे हटाएँ व औजार साफ रखें।", "Consult KVK about approved copper protectants.", "KVK से अनुमोदित कॉपर सुरक्षा की पुष्टि करें।", "Avoid sprinkler irrigation and rotate crops.", "फव्वारा सिंचाई से बचें व फसल चक्र अपनाएँ।"),
    "Cabbage___Downy_mildew": ("cabbage", "fungal", "Downy Mildew (Cabbage)", "पत्तागोभी का डाउनी मिल्ड्यू", "Yellow irregular patches on upper leaves with white mold below.", "ऊपर पीले धब्बे व नीचे सफेद फफूंद की परत।", "Hyaloperonospora parasitica in cool foggy dew.", "ठंड व कोहरे की नमी में फैलता है।", "Ensure proper row spacing for sunlight penetration.", "सही दूरी रखें ताकि धूप पत्तियों तक पहुँचे।", "Ask KVK before using approved downy-mildew sprays.", "दवा से पहले KVK से सलाह लें।", "Maintain weed-free nursery beds.", "नर्सरी में जल निकासी व सफाई रखें।"),
    "Cauliflower___Alternaria_leaf_spot": ("cauliflower", "fungal", "Alternaria Leaf Spot (Cauliflower)", "फूलगोभी का अल्टरनेरिया धब्बा", "Circular dark spots with target rings on older cauliflower leaves.", "पुरानी पत्तियों पर काले-भूरे चक्रदार धब्बे।", "Alternaria brassicae fungus favored by rain/dew.", "बारिश व ओस की नमी में बढ़ता है।", "Remove badly spotted lower leaves carefully.", "संक्रमित निचली पत्तियाँ हटाएँ।", "Confirm approved fungicide sprays with KVK.", "KVK से अनुमोदित दवा की पुष्टि करें।", "Rotate away from cabbage/mustard for 2–3 years.", "गोभी व सरसों से फसल चक्र अपनाएँ।"),
    "Cauliflower___Downy_mildew": ("cauliflower", "fungal", "Downy Mildew (Cauliflower)", "फूलगोभी का डाउनी मिल्ड्यू", "Angular pale yellow spots with white powdery underside.", "पीले कोणीय धब्बे व निचली सतह पर सफेद फफूंद।", "Hyaloperonospora parasitica thriving in cool humidity.", "ठंडी व नम हवा में फैलता है।", "Avoid overhead watering late in the day.", "शाम को ऊपर से पानी न दें।", "Ask KVK for registered protectant fungicides.", "KVK से अनुमोदित दवा पूछें।", "Grow in well-drained raised beds.", "ऊंची क्यारियों और साफ नर्सरी का प्रयोग करें।"),
    "Cucumber___Anthracnose": ("cucumber", "fungal", "Anthracnose (Cucumber)", "खीरे का एन्थ्रेक्नोज रोग", "Circular pale brown spots with dry holes/cracked centers.", "पत्तियों पर गोल भूरे धब्बे जिनका बीच फट/सूख जाता है।", "Colletotrichum orbiculare fungus in warm rainy weather.", "गर्म व बरसाती मौसम में फैलता है।", "Avoid touching wet vines and destroy debris.", "गीली बेलों को न छुएँ व अवशेष हटाएँ।", "Ask KVK for approved fungicide protection.", "KVK से अनुमोदित फफूंदनाशक लें।", "Use certified seed and trellis staking.", "प्रमाणित बीज व मचान विधि अपनाएँ।"),
    "Cucumber___Bacterial_wilt": ("cucumber", "bacterial", "Bacterial Wilt (Cucumber)", "खीरे का जीवाणु उकठा", "Single runners/leaves wilt sharply while still green.", "हरी पत्तियों व लताओं का अचानक मुरझा जाना।", "Erwinia tracheiphila carried by cucumber beetles.", "खीरे के भृंग (बीटल) द्वारा फैलने वाला जीवाणु।", "Control beetles early with row covers/sticky traps and rogue wilted vines.", "ट्रैप से कीट रोकें व मुरझाई बेलें हटाएँ।", "No spray cures bacterial wilt; vector advice via KVK.", "सीधा इलाज नहीं; कीट रोकथाम हेतु KVK से पूछें।", "Keep field weed-free and rotate crops.", "सफाई व फसल चक्र अपनाएँ।"),
    "Cucumber___Downy_mildew": ("cucumber", "fungal", "Downy Mildew (Cucumber)", "खीरे का डाउनी मिल्ड्यू", "Yellow blocky patches strictly bounded by leaf veins.", "पत्ती की नसों से बंधे चौकोर पीले धब्बे।", "Pseudoperonospora cubensis oomycete in damp nights.", "नम रातों व ओस में तेजी से फैलता है।", "Water at roots and prune dense foliage for airflow.", "जड़ पर सिंचाई करें व हवा का संचार बढ़ाएँ।", "Consult KVK for approved downy-mildew protectants.", "KVK से अनुमोदित दवा की पुष्टि करें।", "Plant tolerant hybrids and use staking.", "सहिष्णु किस्में व मचान अपनाएँ।"),
    "Green_chilli___Bacterial_spot": ("green_chilli", "bacterial", "Bacterial Spot (Chilli)", "मिर्च का जीवाणु पत्ती धब्बा", "Small dark water-soaked spots turning brown with yellow halos.", "छोटे गहरे पानी जैसे धब्बे जो पीले किनारे के साथ भूरे पड़ते हैं।", "Xanthomonas bacterium spread by rain splash and seed.", "बारिश व संक्रमित बीज से फैलता है।", "Remove fallen diseased leaves and avoid overhead water.", "गिरी पत्तियाँ हटाएँ व ऊपर से सिंचाई न करें।", "Confirm approved copper bactericide guidance with KVK.", "KVK से अनुमोदित कॉपर स्प्रे पूछें।", "Sow certified seed and rotate with non-solanaceous crops.", "प्रमाणित बीज और फसल चक्र अपनाएँ।"),
    "Green_chilli___Cercospora_leaf_spot": ("green_chilli", "fungal", "Cercospora Frog-Eye Spot (Chilli)", "मिर्च का सर्कोस्पोरा पत्ती धब्बा", "Circular 'frog-eye' spots with grey centers and dark brown rings.", "सफेद-सलेटी केंद्र व गहरे भूरे किनारे वाले गोल धब्बे।", "Cercospora capsici fungus in hot humid weather.", "गर्म व नमी भरे मौसम में फैलता है।", "Remove severely spotted lower foliage.", "अधिक संक्रमित निचली पत्तियाँ हटाएँ।", "Ask KVK for registered fungicide guidance.", "KVK से अनुमोदित फफूंदनाशक लें।", "Maintain proper plant spacing and nutrition.", "उचित दूरी व संतुलित उर्वरक रखें।"),
    "Green_chilli___Leaf_curl_virus": ("green_chilli", "viral", "Chilli Leaf Curl Virus (ChiLCV)", "मिर्च का पत्ती मरोड़ वायरस", "Severe upward curling, crinkling, small bushy leaves, stunted plant.", "पत्तियों का ऊपर मुड़ना, सिकुड़ना व पौधे की बढ़वार रुकना।", "Begomovirus spread by whiteflies (and often thrips/mites co-occur).", "सफेद मक्खी द्वारा फैलने वाला वायरस रोग।", "Install yellow sticky traps, use neem-oil spray, rogue early infected plants.", "पीले चिपचिपे ट्रैप, नीम तेल व शुरुआती रोगी पौधे हटाना।", "No chemical cures virus; consult KVK for vector management.", "वायरस का सीधा इलाज नहीं; कीट रोकथाम हेतु KVK से पूछें।", "Raise chilli seedlings under insect-proof net house.", "कीट-रोधी नेट हाउस में नर्सरी तैयार करें।"),
    "Okra___Downy_mildew": ("okra", "fungal", "Downy Mildew (Okra)", "भिंडी का डाउनी मिल्ड्यू", "Pale yellow angular patches on upper leaves with fuzz underneath.", "ऊपर पीले कोणीय धब्बे व नीचे हल्की फफूंद।", "Fungal/oomycete mildew favored by humid monsoon mornings.", "बरसाती नमी में तेजी से फैलता है।", "Ensure spacing and remove heavily infected lower leaves.", "उचित दूरी रखें व संक्रमित निचली पत्तियाँ हटाएँ।", "Confirm approved fungicide with KVK if spreading.", "KVK से अनुमोदित दवा की सलाह लें।", "Avoid excess watering and waterlogging.", "खेत में जलभराव न होने दें।"),
    "Okra___Leaf_curl_virus": ("okra", "viral", "Okra Leaf Curl / YVMV Virus", "भिंडी का पत्ती मरोड़ / पीला शिरा वायरस", "Upward/downward leaf curling, yellow veins, stunted pods.", "पत्तियों का मुड़ना, नसों का पीला पड़ना व फली छोटी रहना।", "Begomovirus transmitted by whitefly.", "सफेद मक्खी से फैलने वाला वायरस।", "Use yellow sticky traps and remove early infected plants.", "पीले ट्रैप लगाएँ व शुरुआती रोगी पौधे उखाड़ दें।", "No chemical cures virus; ask KVK for whitefly control.", "वायरस का इलाज नहीं; सफेद मक्खी हेतु KVK सलाह लें।", "Sow YVMV/leaf-curl-tolerant okra hybrids.", "रोग-सहिष्णु भिंडी किस्में बोएँ।"),
    "Radish___Black_leaf_spot": ("radish", "fungal", "Black Leaf Spot (Radish)", "मूली का काला पत्ती धब्बा", "Small dark brown to black spots with concentric rings on leaves.", "पत्तियों पर काले-भूरे गोल चक्रदार धब्बे।", "Alternaria brassicae/raphani fungus in cool wet spells.", "ठंडे व नम मौसम में फैलता है।", "Avoid overhead watering and remove dead leaves.", "ऊपर से सिंचाई न करें व सूखी पत्तियाँ साफ करें।", "Consult KVK before any fungicide spray.", "स्प्रे से पहले KVK से सलाह लें।", "Rotate with non-crucifer crops.", "गोभी/सरसों के बिना फसल चक्र अपनाएँ।"),
    "Radish___Downy_mildew": ("radish", "fungal", "Downy Mildew (Radish)", "मूली का डाउनी मिल्ड्यू", "Yellowish blotches on upper side with white downy fuzz below.", "ऊपर पीले धब्बे व नीचे सफेद मखमली फफूंद।", "Hyaloperonospora parasitica in cool damp dew.", "ठंडी ओस व अधिक नमी में बढ़ता है।", "Thin dense rows for good sunlight and air.", "घने पौधों की छंटाई कर हवा-धूप आने दें।", "Ask KVK for registered brassica mildew protectants.", "KVK से अनुमोदित दवा पूछें।", "Grow in well-drained soil beds.", "अच्छी जल निकासी वाली क्यारियाँ बनाएँ।"),
    "Ridge_gourd___Leaf_eating_insect": ("ridge_gourd", "pest", "Leaf-Eating Insect Damage (Ridge Gourd)", "तोरई में पत्ती खाने वाले कीट", "Chewed holes and scalloped margins across green leaves.", "पत्तियों में कटे-फटे छेद व किनारों का खाया जाना।", "Beetles/caterpillars chewing gourd foliage.", "पत्ती खाने वाले भृंग या इल्लियाँ।", "Hand-pick visible larvae and apply neem-based repellent.", "दिखने वाले कीट हाथ से हटाएँ व नीम अर्क छिड़कें।", "Use KVK-approved insecticide only if severe defoliation occurs.", "केवल अधिक नुकसान होने पर KVK सलाह लें।", "Keep field weed-free and scout evenings.", "खेत साफ रखें व शाम को निगरानी करें।"),
    "Ridge_gourd___Insect_egg_mass": ("ridge_gourd", "pest", "Insect Egg Mass & Damage (Ridge Gourd)", "तोरई में कीट के अंडे व पत्ती क्षति", "Clustered insect eggs alongside chewed leaf patches.", "पत्तियों पर कीट के अंडों के गुच्छे व कटी हुई सतह।", "Pest oviposition signaling imminent caterpillar/beetle hatch.", "कीटों के अंडे जिनसे जल्द ही लार्वा निकलते हैं।", "Physically remove and destroy leaves carrying egg masses early.", "अंडे वाली पत्तियाँ तुरंत तोड़कर नष्ट करें।", "Ask KVK before any chemical spray after hatching.", "केवल अंडे फूटने व प्रकोप बढ़ने पर KVK से पूछें।", "Regularly inspect undersides of fresh leaves.", "नई पत्तियों के निचली सतह की नियमित जांच करें।"),
    "Ridge_gourd___Insect_and_mite": ("ridge_gourd", "pest", "Insect & Mite Damage (Ridge Gourd)", "तोरई में कीट व मकड़ी (माइट) क्षति", "Mixed chewing holes, stippling, pale webbing, and leaf curling.", "छेद, पीले बिंदु, हल्का जाला और पत्तियों का सिकुड़ना।", "Combined insect feeding and tiny mite infestation.", "पत्ती खाने वाले कीट और माइट का संयुक्त प्रकोप।", "Spray gentle water jet/neem oil on leaf undersides.", "पत्ती के नीचे हल्की धार/नीम तेल स्प्रे करें।", "Consult KVK for approved acaricide/IPM plan if spreading.", "प्रकोप बढ़ने पर KVK से अनुमोदित IPM सलाह लें।", "Maintain clean vines and avoid excessive dry dust stress.", "सूखी धूल व तनाव से बेलों को बचाएँ।"),
}

WAVE6B_DISEASE_NAMES: dict[str, dict[str, str]] = {}
WAVE6B_DISEASE_PROFILES: dict[str, dict[str, Any]] = {}

for _pref, _ckey in WAVE6B_PREFIX_TO_CROP.items():
    _en = WAVE6B_CROP_NAMES[_ckey]["en"]
    _hi = WAVE6B_CROP_NAMES[_ckey]["hi"]
    _hk = f"{_pref}___healthy"
    WAVE6B_DISEASE_NAMES[_hk] = {"en": f"Healthy {_en} Leaf", "hi": f"स्वस्थ {_hi} की पत्ती"}
    WAVE6B_DISEASE_PROFILES[_hk] = _healthy(_ckey, _en, _hi)

for _key, _t in _SPECS.items():
    _ck, _cat, _nen, _nhi, *rest = _t
    WAVE6B_DISEASE_NAMES[_key] = {"en": _nen, "hi": _nhi}
    WAVE6B_DISEASE_PROFILES[_key] = _dis(_ck, _cat, _nen + " — possible symptom match.", _nhi + " के संभावित लक्षण दिखे हैं।", *rest)
