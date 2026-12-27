"""Agronomic disease & healthy crop profiles for the 15 NEW v2.0 EfficientNetV2-S classes (10 new crops).

Merged cleanly into backend/app/disease_kb.py so existing 15 v1.0 PlantVillage profiles stay untouched.
NOTE: Pesticide guidance names active ingredients / safe practices only — never invents dosages.
Always advises following approved crop-specific labels and local KVK/agricultural officer guidance.
"""

from typing import Any

V2_CROP_NAMES: dict[str, dict[str, str]] = {
    "apple": {
        "en": "Apple", "hi": "सेब", "bho": "सेब", "pa": "ਸੇਬ",
        "mr": "सफरचंद", "gu": "સફરજન", "bn": "আপেল", "ta": "ஆப்பிள்",
        "te": "ఆపిల్", "kn": "ಸೇಬು", "ml": "ആപ്പിൾ", "or": "ସେଓ",
        "es": "Manzana", "fr": "Pomme", "ar": "تفاح",
    },
    "blueberry": {
        "en": "Blueberry", "hi": "ब्लूबेरी", "bho": "ब्लूबेरी", "pa": "ਬਲੂਬੈਰੀ",
        "mr": "ब्लूबेरी", "gu": "બ્લુબેરી", "bn": "ব্লুবেরি", "ta": "புளூபெர்ரி",
        "te": "బ్లూబెర్రీ", "kn": "ಬ್ಲೂಬೆರ್ರಿ", "ml": "ബ്ലൂബെറി", "or": "ବ୍ଲୁବେରୀ",
        "es": "Arándano", "fr": "Myrtille", "ar": "توت أزرق",
    },
    "cherry": {
        "en": "Cherry", "hi": "चेरी", "bho": "चेरी", "pa": "ਚੈਰੀ",
        "mr": "चेरी", "gu": "ચેરી", "bn": "চেরি", "ta": "செர்ரி",
        "te": "చెర్రీ", "kn": "ಚೆರ್ರಿ", "ml": "ചെറി", "or": "ଚେରୀ",
        "es": "Cereza", "fr": "Cerise", "ar": "كرز",
    },
    "corn": {
        "en": "Maize (Corn)", "hi": "मक्का", "bho": "मकई", "pa": "ਮੱਕੀ",
        "mr": "मका", "gu": "મકાઈ", "bn": "ভুট্টা", "ta": "மக்காச்சோளம்",
        "te": "మొక్కజొన్న", "kn": "ಮೆಕ್ಕೆಜೋಳ", "ml": "ചോളം", "or": "ମକା",
        "es": "Maíz", "fr": "Maïs", "ar": "ذرة",
    },
    "grape": {
        "en": "Grape", "hi": "अंगूर", "bho": "अंगूर", "pa": "ਅੰਗੂਰ",
        "mr": "द्राक्ष", "gu": "દ્રાક્ષ", "bn": "আঙুর", "ta": "திராட்சை",
        "te": "ద్రాక్ష", "kn": "ದ್ರಾಕ್ಷಿ", "ml": "മുന്തിരി", "or": "ଅଙ୍ଗୁର",
        "es": "Uva", "fr": "Raisin", "ar": "عنب",
    },
    "peach": {
        "en": "Peach", "hi": "आड़ू", "bho": "आड़ू", "pa": "ਆੜੂ",
        "mr": "पीच (सतालू)", "gu": "પીચ", "bn": "পিচ", "ta": "பீச்",
        "te": "పీచ్", "kn": "ಪೀಚ್", "ml": "പീച്ച്", "or": "ପିଚ୍",
        "es": "Melocotón", "fr": "Pêche", "ar": "خوخ",
    },
    "raspberry": {
        "en": "Raspberry", "hi": "रसभरी (रास्पबेरी)", "bho": "रसभरी", "pa": "ਰਾਸਬੇਰੀ",
        "mr": "रास्पबेरी", "gu": "રાસ્પબેરી", "bn": "রাস্পবেরি", "ta": "ராஸ்பெர்ரி",
        "te": "రాస్ప్‌బెర్రీ", "kn": "ರಾಸ್ಪ್ಬೆರಿ", "ml": "റാസ്ബെറി", "or": "ରାସ୍ପବେରୀ",
        "es": "Frambuesa", "fr": "Framboise", "ar": "توت العليق",
    },
    "soybean": {
        "en": "Soybean", "hi": "सोयाबीन", "bho": "सोयाबीन", "pa": "ਸੋਇਆਬੀਨ",
        "mr": "सोयाबीन", "gu": "સોયાબીન", "bn": "সয়াবিন", "ta": "சோயாபீன்",
        "te": "సోయాబీన్", "kn": "ಸೋಯಾಬೀನ್", "ml": "സോയാബീൻ", "or": "ସୋୟାବିନ୍",
        "es": "Soja", "fr": "Soja", "ar": "فول الصويا",
    },
    "squash": {
        "en": "Squash / Pumpkin / Gourd", "hi": "कद्दू / लौकी / स्क्वैश", "bho": "कोहड़ा / लौकी", "pa": "ਕੱਦੂ / ਘੀਆ",
        "mr": "भोपळा / दुधी", "gu": "કોળું / દૂધી", "bn": "কুমড়া / লাউ", "ta": "பூசணிக்காய் / சுரைக்காய்",
        "te": "గుమ్మడికాయ / సొరకాయ", "kn": "ಕುಂಬಳಕಾಯಿ / ಸೋರೆಕಾಯಿ", "ml": "മത്തങ്ങ / ചുരയ്ക്ക", "or": "କଖାରୁ / ଲାଉ",
        "es": "Calabaza", "fr": "Courge", "ar": "قرع / كوسا",
    },
    "strawberry": {
        "en": "Strawberry", "hi": "स्ट्रॉबेरी", "bho": "स्ट्रॉबेरी", "pa": "ਸਟ੍ਰਾਬੇਰੀ",
        "mr": "स्ट्रॉबेरी", "gu": "સ્ટ્રોબેરી", "bn": "স্ট্রবেরি", "ta": "ஸ்ட்ராபெர்ரி",
        "te": "స్ట్రాబెర్రీ", "kn": "ಸ್ಟ್ರಾಬೆರಿ", "ml": "സ്ട്രോബെറി", "or": "ଷ୍ଟ୍ରବେରୀ",
        "es": "Fresa", "fr": "Fraise", "ar": "فراولة",
    },
}

V2_DISEASE_NAMES: dict[str, dict[str, str]] = {
    "Apple___Cedar_apple_rust": {
        "en": "Cedar Apple Rust", "hi": "सेब का रस्ट रोग (सीडर एप्पल रस्ट)", "bho": "सेब रस्ट रोग",
        "es": "Roya del manzano", "fr": "Rouille grillagée du pommier", "ar": "صدأ التفاح",
    },
    "Apple___Scab": {
        "en": "Apple Scab", "hi": "सेब का स्कैब (धब्बा रोग)", "bho": "सेब स्कैब रोग",
        "es": "Sarna del manzano", "fr": "Tavelure du pommier", "ar": "جرب التفاح",
    },
    "Apple___healthy": {
        "en": "Healthy Apple Leaf", "hi": "स्वस्थ सेब की पत्ती", "bho": "स्वस्थ सेब पत्ता",
        "es": "Hoja de manzana sana", "fr": "Feuille de pommier saine", "ar": "ورقة تفاح سليمة",
    },
    "Blueberry___healthy": {
        "en": "Healthy Blueberry Leaf", "hi": "स्वस्थ ब्लूबेरी पत्ती", "bho": "स्वस्थ ब्लूबेरी पत्ता",
        "es": "Hoja de arándano sana", "fr": "Feuille de myrtille saine", "ar": "ورقة توت أزرق سليمة",
    },
    "Cherry___healthy": {
        "en": "Healthy Cherry Leaf", "hi": "स्वस्थ चेरी पत्ती", "bho": "स्वस्थ चेरी पत्ता",
        "es": "Hoja de cerezo sana", "fr": "Feuille de cerisier saine", "ar": "ورقة كرز سليمة",
    },
    "Corn___Common_rust": {
        "en": "Common Rust (Maize)", "hi": "मक्का का सामान्य रस्ट (गेरुई रोग)", "bho": "मकई के गेरुई रोग",
        "es": "Roya común del maíz", "fr": "Rouille commune du maïs", "ar": "الصدأ الشائع في الذرة",
    },
    "Corn___Gray_leaf_spot": {
        "en": "Gray Leaf Spot (Maize)", "hi": "मक्का का धूसर पत्ती धब्बा (ग्रे लीफ स्पॉट)", "bho": "मकई ग्रे लीफ स्पॉट",
        "es": "Mancha gris de la hoja", "fr": "Tache grise du maïs", "ar": "تبقع الأوراق الرمادي في الذرة",
    },
    "Corn___Leaf_blight": {
        "en": "Northern Leaf Blight (Maize)", "hi": "मक्का का झुलसा रोग (लीफ ब्लाइट)", "bho": "मकई झुलसा रोग",
        "es": "Tizón foliar del maíz", "fr": "Helminthosporiose du maïs", "ar": "لفحة أوراق الذرة",
    },
    "Grape___Black_rot": {
        "en": "Black Rot (Grape)", "hi": "अंगूर का ब्लैक रॉट (काला सड़न रोग)", "bho": "अंगूर काला सड़न रोग",
        "es": "Podredumbre negra de la vid", "fr": "Pourriture noire de la vigne", "ar": "العفن الأسود في العنب",
    },
    "Grape___healthy": {
        "en": "Healthy Grape Leaf", "hi": "स्वस्थ अंगूर की पत्ती", "bho": "स्वस्थ अंगूर पत्ता",
        "es": "Hoja de uva sana", "fr": "Feuille de vigne saine", "ar": "ورقة عنب سليمة",
    },
    "Peach___healthy": {
        "en": "Healthy Peach Leaf", "hi": "स्वस्थ आड़ू की पत्ती", "bho": "स्वस्थ आड़ू पत्ता",
        "es": "Hoja de melocotón sana", "fr": "Feuille de pêcher saine", "ar": "ورقة خوخ سليمة",
    },
    "Raspberry___healthy": {
        "en": "Healthy Raspberry Leaf", "hi": "स्वस्थ रसभरी की पत्ती", "bho": "स्वस्थ रसभरी पत्ता",
        "es": "Hoja de frambuesa sana", "fr": "Feuille de framboisier saine", "ar": "ورقة توت العليق سليمة",
    },
    "Soybean___healthy": {
        "en": "Healthy Soybean Leaf", "hi": "स्वस्थ सोयाबीन की पत्ती", "bho": "स्वस्थ सोयाबीन पत्ता",
        "es": "Hoja de soja sana", "fr": "Feuille de soja saine", "ar": "ورقة فول الصويا سليمة",
    },
    "Squash___Powdery_mildew": {
        "en": "Powdery Mildew", "hi": "चूर्णिल आसिता (पाउडरी मिल्ड्यू / सफेद फफूंद)", "bho": "सफेद फफूंद (पाउडरी मिल्ड्यू)",
        "es": "Oídio (mildiu polvoriento)", "fr": "Oïdium", "ar": "البياض الدقيقي",
    },
    "Strawberry___healthy": {
        "en": "Healthy Strawberry Leaf", "hi": "स्वस्थ स्ट्रॉबेरी की पत्ती", "bho": "स्वस्थ स्ट्रॉबेरी पत्ता",
        "es": "Hoja de fresa sana", "fr": "Feuille de fraise saine", "ar": "ورقة فراولة سليمة",
    },
}

V2_CLASS_TO_CROP: dict[str, str] = {
    "Apple___Cedar_apple_rust": "apple",
    "Apple___Scab": "apple",
    "Apple___healthy": "apple",
    "Blueberry___healthy": "blueberry",
    "Cherry___healthy": "cherry",
    "Corn___Common_rust": "corn",
    "Corn___Gray_leaf_spot": "corn",
    "Corn___Leaf_blight": "corn",
    "Grape___Black_rot": "grape",
    "Grape___healthy": "grape",
    "Peach___healthy": "peach",
    "Raspberry___healthy": "raspberry",
    "Soybean___healthy": "soybean",
    "Squash___Powdery_mildew": "squash",
    "Strawberry___healthy": "strawberry",
}

V2_HEALTHY_KEYS: set[str] = {
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry___healthy",
    "Grape___healthy",
    "Peach___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Strawberry___healthy",
}


def _healthy_profile(crop_key: str, en_name: str, hi_name: str) -> dict[str, Any]:
    return {
        "crop_key": crop_key,
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": f"Your {en_name} leaf looks healthy with no major visible disease spots in this photo.",
            "hi": f"इस फोटो में आपकी {hi_name} की पत्ती स्वस्थ दिख रही है और बीमारी के कोई बड़े लक्षण नहीं हैं।",
        },
        "symptoms": {
            "en": ["Even green leaf surface with no obvious necrotic lesions, rust pustules, or heavy powdery coating."],
            "hi": ["पत्ती सामान्य रूप से हरी है और कोई स्पष्ट काले/भूरे धब्बे या सफेद फफूंद नहीं है।"],
        },
        "causes": {
            "en": ["Good crop hygiene, balanced nutrition, and favorable growing conditions."],
            "hi": ["अच्छी देखभाल, संतुलित पोषण और उपयुक्त मौसम।"],
        },
        "organic_treatments": {
            "en": ["No treatment needed. Continue balanced compost/organic nutrition and periodic field scouting."],
            "hi": ["किसी दवा की जरूरत नहीं है। संतुलित खाद और नियमित निगरानी जारी रखें।"],
        },
        "chemical_treatments": {
            "en": ["Do not spray unnecessary fungicides or pesticides on healthy foliage."],
            "hi": ["स्वस्थ फसल पर अनावश्यक रासायनिक स्प्रे न करें।"],
        },
        "prevention": {
            "en": ["Maintain proper spacing for airflow.", "Water at the root zone in the morning instead of wetting leaves at night.", "Inspect leaves weekly during humid weather."],
            "hi": ["पौधों के बीच उचित दूरी रखें।", "सुबह जड़ों के पास सिंचाई करें, रात में पत्तियाँ गीली न रखें।", "नमी वाले मौसम में हर हफ्ते निगरानी करें।"],
        },
        "precautions": {
            "en": ["If other leaves in the field show symptoms, photograph those close up for a fresh check."],
            "hi": ["यदि खेत की किसी अन्य पत्ती पर लक्षण दिखें, तो उसका अलग से साफ फोटो लेकर जांच करें।"],
        },
    }


V2_DISEASE_PROFILES: dict[str, dict[str, Any]] = {
    "Apple___Cedar_apple_rust": {
        "crop_key": "apple",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible fungal rust infection causing bright yellow-orange spots on upper apple leaves.",
            "hi": "यह सेब में फफूंद से होने वाला रस्ट रोग हो सकता है, जिससे पत्तियों पर पीले-नारंगी धब्बे बनते हैं।",
        },
        "symptoms": {
            "en": ["Bright yellow to orange circular spots on the upper leaf surface.", "Tiny dark dots in the center of spots; tube-like growths underneath later."],
            "hi": ["पत्ती के ऊपरी हिस्से पर चमकीले पीले-नारंगी गोल धब्बे।", "धब्बों के बीच में छोटे काले बिंदु और बाद में निचली सतह पर उभार।"],
        },
        "causes": {
            "en": ["Fungal pathogen (Gymnosporangium juniperi-virginianae) spreading in wet spring weather from nearby juniper/cedar hosts."],
            "hi": ["नमी और बारिश वाले मौसम में आसपास के जुनिपर/सीडर पेड़ों से फैलने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Prune heavily infected twigs and remove fallen infected leaves.", "Use sulfur-based organic protectants only as recommended locally.", "Avoid wetting foliage during irrigation."],
            "hi": ["अधिक संक्रमित टहनियों की छंटाई करें और गिरी हुई पत्तियाँ हटा दें।", "स्थानीय सलाह पर सल्फर-आधारित जैविक सुरक्षा अपनाएँ।", "सिंचाई में पत्तियाँ गीली होने से बचाएँ।"],
        },
        "chemical_treatments": {
            "en": ["Consult your local horticulture officer / KVK about approved protectant fungicides (e.g., myclobutanil, mancozeb, or captan where registered for apple).", "Strictly follow the product label for timing and dose."],
            "hi": ["स्थानीय बागवानी अधिकारी या कृषि विज्ञान केंद्र (KVK) से सेब के लिए अनुमोदित फफूंदनाशी (जैसे माइक्लोब्यूटानिल या मैनकोज़ेब) की सही सलाह लें।", "दवा के लेबल पर दी गई मात्रा और समय का ही पालन करें।"],
        },
        "prevention": {
            "en": ["Plant rust-resistant apple varieties where feasible.", "Improve orchard airflow through winter pruning.", "Remove nearby alternate cedar/juniper galls if permitted."],
            "hi": ["रोग-रोधी सेब किस्में चुनें।", "सर्दियों में छंटाई कर हवा का प्रवाह अच्छा रखें।", "आसपास के संभावित स्रोत हटाएँ।"],
        },
        "precautions": {
            "en": ["Wear protective gear during spraying and observe pre-harvest intervals."],
            "hi": ["स्प्रे करते समय सुरक्षा उपकरण पहनें और तुड़ाई से पहले का सुरक्षित अंतराल मानें।"],
        },
    },
    "Apple___Scab": {
        "crop_key": "apple",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Apple Scab fungal disease causing olive-green to dark velvety lesions on leaves and fruit.",
            "hi": "यह सेब का स्कैब (फफूंद) रोग हो सकता है, जिससे पत्तियों और फलों पर मखमली काले-हरे धब्बे पड़ते हैं।",
        },
        "symptoms": {
            "en": ["Olive-green, brown, or black velvety circular spots on leaves.", "Leaves may curl, yellow, and drop prematurely."],
            "hi": ["पत्तियों पर जैतूनी-हरे, भूरे या काले मखमली गोल धब्बे।", "पत्तियाँ मुड़कर पीली पड़ सकती हैं और समय से पहले गिर सकती हैं।"],
        },
        "causes": {
            "en": ["Fungus Venturia inaequalis thriving in cool, wet, and humid spring periods."],
            "hi": ["ठंडे, नम और लगातार बारिश वाले मौसम में तेजी से बढ़ने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Rake and compost/destroy fallen leaves in autumn to cut overwintering spores.", "Improve canopy airflow via proper pruning.", "Consider approved organic copper or sulfur sprays only during safe weather windows."],
            "hi": ["पतझड़ में गिरी हुई पत्तियाँ इकट्ठा करके नष्ट करें ताकि फफूंद अगले साल न फैले।", "छंटाई करके पेड़ों में हवा और धूप आने दें।", "स्थानीय सलाह पर सुरक्षित जैविक उपचार अपनाएँ।"],
        },
        "chemical_treatments": {
            "en": ["Ask local horticulture experts about registered apple scab fungicides (e.g., captan, dodine, or mancozeb, rotated to avoid resistance).", "Never invent or exceed label dosages."],
            "hi": ["अनुमोदित फफूंदनाशी (जैसे कैप्टान या मैनकोज़ेब) के लिए स्थानीय बागवानी विभाग या KVK से सलाह लें।", "लेबल के अनुसार ही छिड़काव करें।"],
        },
        "prevention": {
            "en": ["Choose scab-tolerant cultivars.", "Sanitize orchard floor after harvest.", "Avoid dense canopy shading."],
            "hi": ["स्कैब-रोधी किस्में लगाएँ।", "तुड़ाई के बाद बाग की सफाई रखें।", "पेड़ों की घनी टहनियाँ समय पर छांटें।"],
        },
        "precautions": {
            "en": ["Avoid spraying copper during hot weather or sensitive bloom stages to prevent leaf burn."],
            "hi": ["तेज गर्मी या फूल आने के संवेदनशील समय पर गलत स्प्रे से बचें।"],
        },
    },
    "Corn___Common_rust": {
        "crop_key": "corn",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Maize Common Rust characterized by reddish-brown raised pustules on both leaf surfaces.",
            "hi": "यह मक्का का सामान्य रस्ट (गेरुई) रोग हो सकता है, जिसमें पत्तियों के दोनों ओर लाल-भूरे उभरे दाने बनते हैं।",
        },
        "symptoms": {
            "en": ["Cinnamon-brown to brick-red elongated pustules scattered on upper and lower leaf surfaces.", "Leaves turn yellow and dry under heavy infection."],
            "hi": ["पत्ती की दोनों सतहों पर लाल-भूरे या जंग जैसे उभरे हुए फफोले।", "अधिक प्रकोप में पत्तियाँ पीली पड़कर सूखने लगती हैं।"],
        },
        "causes": {
            "en": ["Airborne fungal spores (Puccinia sorghi) favored by cool-to-moderate temperatures and high humidity/dew."],
            "hi": ["हल्की ठंड, अधिक नमी और ओस में हवा से फैलने वाले फफूंद बीजाणु।"],
        },
        "organic_treatments": {
            "en": ["Ensure balanced nitrogen and potassium (avoid excess lush nitrogen).", "Remove severely infected debris after harvest.", "Monitor early — mild rust rarely requires emergency spraying."],
            "hi": ["नाइट्रोजन और पोटाश की संतुलित मात्रा दें (अधिक यूरिया से बचें)।", "कटाई के बाद संक्रमित अवशेष हटाएँ।", "हल्के प्रकोप में नियमित निगरानी पर्याप्त होती है।"],
        },
        "chemical_treatments": {
            "en": ["If pustules spread rapidly before tasseling/silking, consult your local agriculture officer regarding approved foliar fungicides (e.g., azoxystrobin or propiconazole-based formulations registered for maize)."],
            "hi": ["यदि फूल/मंजरी आने से पहले रोग तेजी से फैले, तो कृषि अधिकारी की सलाह से मक्का के लिए अनुमोदित फफूंदनाशी का उपयोग करें।"],
        },
        "prevention": {
            "en": ["Use rust-resistant maize hybrids.", "Sow on time to avoid peak cool humid periods.", "Maintain proper plant density for airflow."],
            "hi": ["रोग-रोधी मक्का संकर किस्में बोएँ।", "सही समय पर बुवाई करें।", "पौधों के बीच उचित दूरी रखें।"],
        },
        "precautions": {
            "en": ["Always inspect multiple plants across the field before deciding to spray."],
            "hi": ["स्प्रे का निर्णय लेने से पहले खेत में कई पौधों की जांच करें।"],
        },
    },
    "Corn___Gray_leaf_spot": {
        "crop_key": "corn",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Gray Leaf Spot in maize causing rectangular gray-tan lesions aligned with leaf veins.",
            "hi": "यह मक्का का धूसर पत्ती धब्बा (ग्रे लीफ स्पॉट) हो सकता है, जिसमें नसों के बीच आयताकार भूरे-धूसर धब्बे बनते हैं।",
        },
        "symptoms": {
            "en": ["Long, narrow, rectangular gray-to-tan lesions bounded strictly by leaf veins.", "Lesions coalesce and blight entire leaves in humid weather."],
            "hi": ["पत्तियों की नसों के बीच लंबे और चौकोर धूसर-भूरे धब्बे।", "ज्यादा नमी होने पर धब्बे मिलकर पूरी पत्ती सुखा सकते हैं।"],
        },
        "causes": {
            "en": ["Fungus Cercospora zeae-maydis surviving in crop residue during warm, foggy, and humid spells."],
            "hi": ["गर्म व नम मौसम में पुराने फसल अवशेषों से फैलने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Practice crop rotation away from maize for at least one season.", "Incorporate or clear infected crop residue cleanly after harvest."],
            "hi": ["अगले मौसम में फसल चक्र अपनाएँ।", "कटाई के बाद रोगग्रस्त अवशेषों को साफ करें या मिट्टी में अच्छी तरह दबाएँ।"],
        },
        "chemical_treatments": {
            "en": ["Consult KVK/agriculture officer for approved strobilurin or triazole fungicides registered for maize gray leaf spot; strictly follow label guidance."],
            "hi": ["गम्भीर प्रकोप में KVK या कृषि अधिकारी से अनुमोदित फफूंदनाशी की सलाह लें।"],
        },
        "prevention": {
            "en": ["Grow tolerant/resistant maize hybrids.", "Avoid continuous monocropping of maize.", "Ensure good field drainage."],
            "hi": ["सहिष्णु मक्का किस्में चुनें।", "लगातार एक ही खेत में मक्का न उगाएँ।", "खेत में जल निकासी अच्छी रखें।"],
        },
        "precautions": {
            "en": ["Early field testing is important because Gray Leaf Spot can resemble Northern Leaf Blight — confirm before spraying."],
            "hi": ["ग्रे लीफ स्पॉट और लीफ ब्लाइट दिखने में समान हो सकते हैं — स्प्रे से पहले पुष्टि जरूर करें।"],
        },
    },
    "Corn___Leaf_blight": {
        "crop_key": "corn",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Northern Corn Leaf Blight causing long cigar-shaped gray-green to tan lesions.",
            "hi": "यह मक्का का लीफ ब्लाइट (झुलसा रोग) हो सकता है, जिससे पत्तियों पर लंबे सिगार के आकार के धब्बे पड़ते हैं।",
        },
        "symptoms": {
            "en": ["Long elliptical (cigar-shaped) grayish-green to tan lesions along leaf blades.", "Lower leaves affected first, moving upward in wet conditions."],
            "hi": ["पत्तियों पर लंबे, अंडाकार हरे-धूसर से भूरे रंग के धब्बे।", "पहले नीचे की पत्तियाँ प्रभावित होती हैं और नमी में रोग ऊपर बढ़ता है।"],
        },
        "causes": {
            "en": ["Fungus Exserohilum turcicum favored by moderate temperatures, heavy dew, and prolonged leaf wetness."],
            "hi": ["ओस, हल्की ठंडक और देर तक पत्तियाँ गीली रहने पर फैलने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Rotate crops with legumes or non-host grains.", "Manage infected stubble after harvest to reduce spore survival.", "Maintain balanced crop nutrition."],
            "hi": ["दलहनी या अन्य फसलों के साथ फसल चक्र अपनाएँ।", "कटाई के बाद रोगी अवशेष हटाएँ।", "संतुलित उर्वरक दें।"],
        },
        "chemical_treatments": {
            "en": ["Where upper leaves near the ear are threatened, ask your local agriculture officer about approved maize foliar fungicides (e.g., azoxystrobin/propiconazole or mancozeb per local recommendation)."],
            "hi": ["भुट्टे के आसपास की पत्तियाँ सुरक्षित रखने हेतु स्थानीय कृषि अधिकारी से अनुमोदित फफूंदनाशी की सलाह लें।"],
        },
        "prevention": {
            "en": ["Plant resistant hybrids.", "Keep weeds under control to speed morning drying.", "Practice crop rotation."],
            "hi": ["रोग-रोधी किस्में बोएँ।", "खरपतवार नियंत्रण रखें।", "फसल चक्र अपनाएँ।"],
        },
        "precautions": {
            "en": ["Follow safe spray timing and never apply unapproved pesticide mixtures."],
            "hi": ["अनावश्यक दवाओं का मिश्रण न बनाएँ और सुरक्षा नियम मानें।"],
        },
    },
    "Grape___Black_rot": {
        "crop_key": "grape",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Grape Black Rot causing reddish-brown spots with dark borders on leaves and shriveled dark berries.",
            "hi": "यह अंगूर का ब्लैक रॉट (काला सड़न रोग) हो सकता है, जिससे पत्तियों पर गहरे किनारों वाले भूरे धब्बे बनते हैं।",
        },
        "symptoms": {
            "en": ["Small circular reddish-brown leaf spots with thin dark margins and tiny black spore dots.", "Affected berries can turn brown, shrivel, and dry into hard black mummies."],
            "hi": ["पत्तियों पर लाल-भूरे गोल धब्बे जिनके किनारे गहरे काले हों।", "संक्रमित अंगूर के दाने सिकुड़कर सूखे काले दानों में बदल सकते हैं।"],
        },
        "causes": {
            "en": ["Fungus Guignardia bidwellii thriving in warm, rainy, and humid weather."],
            "hi": ["गर्म, बारिश और उच्च नमी वाले मौसम में फैलने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Remove and destroy mummified berries and heavily infected leaves immediately.", "Prune canopy for better sunlight and faster leaf drying.", "Use approved organic copper/sulfur sprays only per local guidance."],
            "hi": ["सूखे काले दानों और रोगी पत्तियों को तुरंत हटाकर नष्ट करें।", "लताओं की छंटाई करें ताकि धूप व हवा लगे।", "स्थानीय सलाह पर ही जैविक स्प्रे अपनाएँ।"],
        },
        "chemical_treatments": {
            "en": ["Consult your grape/horticulture officer about approved protectant fungicides (such as mancozeb, captan, or myclobutanil where registered for grapes). Follow label intervals strictly."],
            "hi": ["बागवानी अधिकारी या NRC अंगूर/KVK की सलाह से अनुमोदित फफूंदनाशी (जैसे मैनकोज़ेब या कैप्टान) उपयोग करें।"],
        },
        "prevention": {
            "en": ["Sanitize trellis wires and remove overwintered mummies after pruning.", "Improve vineyard air circulation.", "Avoid overhead irrigation."],
            "hi": ["छंटाई के बाद पुराने सूखे दाने हटा दें।", "बगीचे में हवा का संचार अच्छा रखें।", "ऊपर से फव्वारा सिंचाई से बचें।"],
        },
        "precautions": {
            "en": ["Observe pre-harvest intervals strictly before marketing table grapes."],
            "hi": ["बाजार में फल बेचने से पहले सुरक्षित अंतराल (PHI) का पालन अवश्य करें।"],
        },
    },
    "Squash___Powdery_mildew": {
        "crop_key": "squash",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Possible Powdery Mildew showing white powdery fungal patches across squash/gourd/pumpkin leaves.",
            "hi": "यह कद्दूवर्गीय फसल में पाउडरी मिल्ड्यू (सफेद फफूंद) रोग हो सकता है, जिससे पत्तियों पर सफेद पाउडर जैसी परत जम जाती है।",
        },
        "symptoms": {
            "en": ["White, flour-like powdery spots on upper and/or lower leaf surfaces and stems.", "Infected leaves yellow, curl, dry out, and shorten harvest life."],
            "hi": ["पत्तियों और तनों पर सफेद आटे/पाउडर जैसे धब्बे।", "पत्तियाँ पीली होकर मुड़ने और सूखने लगती हैं।"],
        },
        "causes": {
            "en": ["Fungal pathogens (e.g., Podosphaera xanthii) spreading rapidly in warm dry days paired with humid nights and shade."],
            "hi": ["गर्म दिन, नम रात और घनी छांव वाले वातावरण में तेजी से फैलने वाली फफूंद।"],
        },
        "organic_treatments": {
            "en": ["Remove oldest heavily coated leaves to boost airflow.", "Apply diluted neem oil or approved potassium bicarbonate / sulfur protectants in cool evening hours (test on one leaf first)."],
            "hi": ["सबसे ज्यादा सफेद परत वाली पुरानी पत्तियाँ हटाएँ।", "ठंडे शाम के समय नीम तेल या अनुमोदित जैविक/सल्फर स्प्रे (पहले एक पत्ती पर जांचकर) करें।"],
        },
        "chemical_treatments": {
            "en": ["For severe spread, ask your local agriculture officer about approved cucurbit powdery mildew fungicides (e.g., wettable sulfur, azoxystrobin, or tebuconazole per registered label)."],
            "hi": ["तेज फैलाव होने पर स्थानीय कृषि अधिकारी से कद्दूवर्गीय फसलों के लिए अनुमोदित फफूंदनाशी की सलाह लें।"],
        },
        "prevention": {
            "en": ["Space vines properly for full sun and airflow.", "Avoid excess nitrogen fertilization.", "Plant resistant squash/gourd hybrids."],
            "hi": ["बेलों के बीच पर्याप्त दूरी और धूप रखें।", "अधिक नाइट्रोजन खाद देने से बचें।", "रोग-रोधी किस्में चुनें।"],
        },
        "precautions": {
            "en": ["Avoid applying sulfur or oils in extreme midday heat to prevent leaf scorching."],
            "hi": ["दोपहर की तेज धूप में सल्फर या तेल स्प्रे करने से पत्तियाँ जल सकती हैं।"],
        },
    },
    "Apple___healthy": _healthy_profile("apple", "Apple", "सेब"),
    "Blueberry___healthy": _healthy_profile("blueberry", "Blueberry", "ब्लूबेरी"),
    "Cherry___healthy": _healthy_profile("cherry", "Cherry", "चेरी"),
    "Grape___healthy": _healthy_profile("grape", "Grape", "अंगूर"),
    "Peach___healthy": _healthy_profile("peach", "Peach", "आड़ू"),
    "Raspberry___healthy": _healthy_profile("raspberry", "Raspberry", "रसभरी"),
    "Soybean___healthy": _healthy_profile("soybean", "Soybean", "सोयाबीन"),
    "Strawberry___healthy": _healthy_profile("strawberry", "Strawberry", "स्ट्रॉबेरी"),
}
