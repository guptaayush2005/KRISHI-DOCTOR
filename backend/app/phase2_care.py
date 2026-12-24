"""Phase 2 structured Irrigation, Follow-Up Care, and Active-Ingredient guidance for all 15 classes.

Merged automatically into disease_kb.build_base_report so Phase 1 knowledge stays intact
and every disease report delivers all 8 required sections without inventing pesticide dosages.
"""

from typing import Any

EXTRA_CARE_GUIDANCE: dict[str, dict[str, Any]] = {
    "Tomato_Late_blight": {
        "active_ingredients": ["Mancozeb", "Copper Hydroxide / Copper Oxychloride", "Chlorothalonil", "Azoxystrobin (protectant/systemic classes)"],
        "irrigation": {
            "en": [
                "Immediately stop overhead/sprinkler watering to prevent wet foliage.",
                "Irrigate strictly at soil level using drip or furrow channels in the early morning.",
                "Ensure fast field drainage so standing water does not keep humidity trapped around lower stems.",
            ],
            "hi": [
                "पत्तियों पर ऊपर से पानी (फव्वारा सिंचाई) तुरंत बंद करें।",
                "केवल सुबह के समय ड्रिप या नाली से जड़ के पास सिंचाई करें ताकि शाम तक पत्तियां सूख जाएं।",
                "खेत में पानी न रुकने दें; अच्छी जल निकासी रखें ताकि नमी न बढ़े।",
            ],
        },
        "follow_up": {
            "en": [
                "Re-inspect leaves, stems, and nearby potato plots every 3 days during cool or humid weather.",
                "Upload a fresh close-up photo in 5–7 days to track whether new growth remains clean.",
                "Keep a record of removed foliage and weather alerts in your KRISHI DOCTOR Dashboard.",
            ],
            "hi": [
                "ठंडे और नम मौसम में हर 3 दिन में नई पत्तियों, तनों और पास के आलू के खेतों की जांच करें।",
                "5–7 दिन बाद नई पत्तियों की दोबारा फोटो स्कैन करें ताकि सुधार पता चल सके।",
                "हटाई गई पत्तियों और मौसम जोखिम की निगरानी अपने डैशबोर्ड में सुरक्षित रखें।",
            ],
        },
    },
    "Tomato_Early_blight": {
        "active_ingredients": ["Mancozeb", "Chlorothalonil", "Azoxystrobin", "Copper-based protectants"],
        "irrigation": {
            "en": [
                "Water at the root zone in the morning; never irrigate leaves late in the evening.",
                "Avoid alternating extreme drought and heavy flooding, which stresses plants and accelerates blight.",
                "Add organic mulch to reduce soil-borne spores splashing up onto lower leaves during watering.",
            ],
            "hi": [
                "सुबह के समय जड़ के पास पानी दें; शाम या रात में पत्तियों पर पानी न डालें।",
                "पौधों को सूखे या अत्यधिक पानी के तनाव से बचाएं और नियमित नमी बनाए रखें।",
                "मल्चिंग (पुआल/सूखी घास) करें ताकि सिंचाई के छींटों से मिट्टी पत्तियों पर न उड़े।",
            ],
        },
        "follow_up": {
            "en": [
                "Inspect lower older leaves weekly and promptly prune newly spotted foliage.",
                "Check balanced plant nutrition (potassium & nitrogen) with your local KVK.",
                "Re-scan after 7–10 days to verify disease progression has slowed.",
            ],
            "hi": [
                "हर सप्ताह नीचे की पुरानी पत्तियों की जांच करें और नए धब्बेदार पत्तों को हटा दें।",
                "स्थानीय KVK से संतुलित पोषण (नाइट्रोजन व पोटाश) की सलाह लें।",
                "7–10 दिन बाद दोबारा स्कैन करके देखें कि रोग रुका या नहीं।",
            ],
        },
    },
    "Tomato_Bacterial_spot": {
        "active_ingredients": ["Copper Hydroxide", "Copper Oxychloride (approved bacterial protectants)"],
        "irrigation": {
            "en": [
                "Strictly avoid overhead sprinkler irrigation because water droplets spread bacteria plant-to-plant.",
                "Use drip lines under mulch to keep both canopy and fruit surface dry.",
                "Do not enter or irrigate fields while foliage is wet with dew or rain.",
            ],
            "hi": [
                "फव्वारा (ओवरहेड) सिंचाई बिल्कुल न करें क्योंकि पानी के छींटे जीवाणु को तेजी से फैलाते हैं।",
                "मल्चिंग के नीचे ड्रिप सिंचाई अपनाएं ताकि पत्तियां और फल सूखे रहें।",
                "ओस या बारिश में भीगे पौधों को न छुएं।",
            ],
        },
        "follow_up": {
            "en": [
                "Watch newly emerging shoots and young green fruits weekly for fresh dark specks.",
                "Disinfect pruning tools between rows and wash hands thoroughly.",
                "Avoid saving seeds from any plot with confirmed bacterial spot.",
            ],
            "hi": [
                "हर सप्ताह नई टहनियों और कच्चे फलों पर नए काले दागों की जांच करें।",
                "कतार बदलने पर औजारों को साफ करें और हाथ अच्छी तरह धोएं।",
                "इस फसल से अगले सीजन के लिए बीज न रखें।",
            ],
        },
    },
    "Tomato_Leaf_Mold": {
        "active_ingredients": ["Chlorothalonil", "Copper-based protectants", "Azoxystrobin (polyhouse/field approved labels)"],
        "irrigation": {
            "en": [
                "Irrigate strictly at soil level in the morning so greenhouse/field humidity drops before night.",
                "Avoid over-watering, which raises relative humidity above the 85% risk zone.",
            ],
            "hi": [
                "सुबह केवल मिट्टी में पानी दें ताकि रात होने से पहले नमी कम हो जाए।",
                "जरूरत से ज्यादा सिंचाई न करें, जिससे पॉलीहाउस/खेत की नमी 85% से ऊपर न जाए।",
            ],
        },
        "follow_up": {
            "en": [
                "Track daily humidity and inspect the undersides of lower leaves every 4–5 days.",
                "Keep polyhouse vents/side nets clear for continuous airflow.",
            ],
            "hi": [
                "हर 4–5 दिन में नमी और नीचे की पत्तियों की उलटी सतह की जांच करें।",
                "पॉलीहाउस के वेंटिलेशन और जाली को हवा आने के लिए खुला रखें।",
            ],
        },
    },
    "Tomato_Septoria_leaf_spot": {
        "active_ingredients": ["Mancozeb", "Chlorothalonil", "Copper Hydroxide"],
        "irrigation": {
            "en": [
                "Eliminate splash watering — switch to drip or gentle furrow irrigation near the root base.",
                "Water early in the morning so any stray moisture dries rapidly.",
            ],
            "hi": [
                "मिट्टी के छींटे रोकने के लिए केवल ड्रिप या नाली से जड़ के पास पानी दें।",
                "सिंचाई सुबह करें ताकि पत्तियों पर आई नमी जल्दी सूख जाए।",
            ],
        },
        "follow_up": {
            "en": [
                "Monitor upward spread from bottom leaves weekly after rainfall.",
                "Clean and clear all fallen leaves from furrows.",
            ],
            "hi": [
                "बारिश के बाद हर हफ्ते जांचें कि धब्बे ऊपर की पत्तियों पर तो नहीं बढ़ रहे।",
                "नालियों में गिरी सूखी पत्तियां साफ कर दें।",
            ],
        },
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "active_ingredients": ["Targeted registered miticides/acaricides only (e.g., Spiromesifen / Abamectin classes per local KVK approval; avoid broad-spectrum insecticides)"],
        "irrigation": {
            "en": [
                "Keep steady, adequate soil moisture — drought-stressed plants attract heavier mite outbreaks.",
                "Occasional gentle clean-water misting under dusty leaves can physically lower mite buildup.",
            ],
            "hi": [
                "खेत में संतुलित नमी बनाए रखें — सूखे के तनाव वाले पौधों पर लाल मकड़ी तेजी से बढ़ती है।",
                "धूल भरी पत्तियों की निचली सतह को कभी-कभी साफ पानी से हल्का धोना मददगार होता है।",
            ],
        },
        "follow_up": {
            "en": [
                "Check leaf undersides weekly with a hand lens for moving mites, stippling, and fine webbing.",
                "Monitor dusty field borders first during hot dry weeks.",
            ],
            "hi": [
                "गर्म और सूखे दिनों में हर सप्ताह पत्तियों की उलटी तरफ मकड़ी और जाले की जांच करें।",
                "धूल वाले खेत के किनारों पर पहले ध्यान दें।",
            ],
        },
    },
    "Tomato__Target_Spot": {
        "active_ingredients": ["Chlorothalonil", "Azoxystrobin", "Mancozeb"],
        "irrigation": {
            "en": [
                "Use base/drip irrigation in the morning to avoid prolonged overnight leaf wetness.",
                "Ensure good row drainage during monsoon or humid weeks.",
            ],
            "hi": [
                "सुबह जड़ के पास/ड्रिप से सिंचाई करें ताकि रातभर पत्तियां गीली न रहें।",
                "बरसात और नमी के दिनों में जल निकासी अच्छी रखें।",
            ],
        },
        "follow_up": {
            "en": [
                "Inspect both foliage and developing fruits for expanding concentric lesions.",
                "Re-scan affected plants after 7 days to track recovery.",
            ],
            "hi": [
                "पत्तियों और बढ़ते फलों दोनों पर छल्लेदार धब्बों की निगरानी रखें।",
                "7 दिन बाद दोबारा स्कैन करके स्थिति की तुलना करें।",
            ],
        },
    },
    "Tomato__Tomato_mosaic_virus": {
        "active_ingredients": ["No chemical cure exists for plant viruses — focus on strict hygiene and resistant varieties"],
        "irrigation": {
            "en": [
                "Keep healthy plants hydrated consistently to reduce secondary stress.",
                "Avoid splash tools/hoses contacting infected plants and then healthy rows.",
            ],
            "hi": [
                "स्वस्थ पौधों में नियमित और संतुलित नमी बनाए रखें।",
                "संक्रमित पौधों को छूने वाले पाइप या औजार स्वस्थ पौधों पर न लगाएं।",
            ],
        },
        "follow_up": {
            "en": [
                "Scout healthy rows first every week; isolate/remove confirmed symptomatic plants carefully.",
                "Plan resistant hybrids (ToMV-resistant) for the next planting cycle.",
            ],
            "hi": [
                "हर हफ्ते पहले स्वस्थ कतारों की जांच करें और संदिग्ध पौधों को अंत में देखें।",
                "अगली बुवाई में मोज़ेक-प्रतिरोधी किस्मों का चुनाव करें।",
            ],
        },
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "active_ingredients": ["No chemical cure for the virus — local KVK-approved whitefly vector control only"],
        "irrigation": {
            "en": [
                "Provide steady moisture so mildly affected plants avoid severe drought stunting.",
                "Maintain clean weed-free borders around irrigation channels where whiteflies shelter.",
            ],
            "hi": [
                "संतुलित नमी बनाए रखें ताकि पौधे सूखे के अतिरिक्त तनाव में न आएं।",
                "सिंचाई की नालियों और मेड़ों के पास खरपतवार साफ रखें ताकि सफेद मक्खी को जगह न मिले।",
            ],
        },
        "follow_up": {
            "en": [
                "Count/check yellow sticky traps twice a week to track whitefly pressure.",
                "Monitor new terminal shoots for fresh curling and immediately remove badly infected young plants.",
            ],
            "hi": [
                "सफेद मक्खी की संख्या जांचने के लिए सप्ताह में दो बार पीले चिपचिपे ट्रैप देखें।",
                "नई ऊपरी पत्तियों में मरोड़ दिखते ही गंभीर रूप से संक्रमित छोटे पौधे हटा दें।",
            ],
        },
    },
    "Potato___Early_blight": {
        "active_ingredients": ["Mancozeb", "Chlorothalonil", "Azoxystrobin"],
        "irrigation": {
            "en": [
                "Avoid overhead sprinklers late in the day; irrigate furrows in the morning.",
                "Keep soil moisture uniform during tuber bulking to minimize crop stress.",
            ],
            "hi": [
                "शाम को ऊपर से सिंचाई न करें; सुबह नाली के माध्यम से पानी दें।",
                "आलू (कंद) बनते समय मिट्टी में एक समान नमी बनाए रखें।",
            ],
        },
        "follow_up": {
            "en": [
                "Monitor lower leaves weekly after flowering and ensure balanced potassium nutrition.",
                "Re-scan after 7 days to verify spots are not spreading rapidly upward.",
            ],
            "hi": [
                "फूल आने के बाद हर हफ्ते निचली पत्तियों और संतुलित पोटाश पोषण पर ध्यान दें।",
                "7 दिन बाद दोबारा जांच कर प्रगति की तुलना करें।",
            ],
        },
    },
    "Potato___Late_blight": {
        "active_ingredients": ["Mancozeb", "Copper-based protectants", "Approved systemic late-blight classes per local KVK guidance"],
        "irrigation": {
            "en": [
                "Stop overhead irrigation immediately during foggy or cool wet weather.",
                "Avoid waterlogging in ridges — good drainage reduces tuber rot risk.",
            ],
            "hi": [
                "कोहरे और ठंडे मौसम में ऊपर से सिंचाई तुरंत बंद करें।",
                "मेड़ों में पानी न भरने दें; अच्छी जल निकासी से कंद सड़ने का खतरा कम होता है।",
            ],
        },
        "follow_up": {
            "en": [
                "Inspect the field every 2–3 days during humid/foggy spells.",
                "Contact your local KVK promptly if dark patches spread rapidly across multiple rows.",
            ],
            "hi": [
                "कोहरे या नमी वाले दिनों में हर 2–3 दिन में खेत का निरीक्षण करें।",
                "यदि धब्बे कई कतारों में तेजी से फैलें तो तुरंत स्थानीय KVK से संपर्क करें।",
            ],
        },
    },
    "Pepper__bell___Bacterial_spot": {
        "active_ingredients": ["Copper Hydroxide", "Copper Oxychloride"],
        "irrigation": {
            "en": [
                "Use drip or soil-level watering strictly; avoid splashing foliage or fruits.",
                "Water in the morning and never handle wet plants.",
            ],
            "hi": [
                "केवल ड्रिप या जड़ में सिंचाई करें; पत्तियों व फलों पर पानी के छींटे न पड़ने दें।",
                "सुबह सिंचाई करें और गीले पौधों को न छुएं।",
            ],
        },
        "follow_up": {
            "en": [
                "Check new growth and fruit shoulders weekly after rainy periods.",
                "Sanitize shears and keep field borders clean.",
            ],
            "hi": [
                "बारिश के बाद हर हफ्ते नई पत्तियों और फलों की जांच करें।",
                "कैंची/औजार साफ रखें और खेत की मेड़ें साफ-सुथरी रखें।",
            ],
        },
    },
}

DEFAULT_HEALTHY_CARE = {
    "active_ingredients": [],
    "irrigation": {
        "en": [
            "Continue watering gently at the root zone in the early morning.",
            "Avoid over-watering or prolonged standing water around stems.",
        ],
        "hi": [
            "सुबह के समय जड़ के पास हल्की और संतुलित सिंचाई जारी रखें।",
            "खेत में अधिक पानी या जलभराव न होने दें।",
        ],
    },
    "follow_up": {
        "en": [
            "Do a routine weekly scan of both upper and lower leaves, especially after rain or fog.",
            "Maintain balanced compost/nutrition and keep watching weather alerts.",
        ],
        "hi": [
            "हर हफ्ते (खासकर बारिश या कोहरे के बाद) पत्तियों की सामान्य जांच करते रहें।",
            "संतुलित खाद/पोषण और मौसम जोखिम अलर्ट पर नजर बनाए रखें।",
        ],
    },
}
