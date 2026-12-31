"""Comprehensive agronomic disease knowledge base for all 15 PlantVillage classes.

Includes Hindi & English master records plus localized crop/disease/section metadata
for all 12 supported Indian languages. When GEMINI_API_KEY is configured, detailed
recommendations can also be dynamically adapted in any of the 12 languages.
"""

from typing import Any
from .phase2_care import DEFAULT_HEALTHY_CARE, EXTRA_CARE_GUIDANCE

# Crop names across all 12 languages
CROP_NAMES: dict[str, dict[str, str]] = {
    "tomato": {
        "en": "Tomato", "hi": "टमाटर", "bho": "टमाटर", "pa": "ਟਮਾਟਰ",
        "mr": "टोमॅटो", "gu": "ટામેટા", "bn": "টমেটো", "ta": "தக்காளி",
        "te": "టమోటా", "kn": "ಟೊಮೇಟೊ", "ml": "തക്കാളി", "or": "ଟମାଟୋ",
    },
    "potato": {
        "en": "Potato", "hi": "आलू", "bho": "आलू", "pa": "ਆਲੂ",
        "mr": "बटाटा", "gu": "બટાકા", "bn": "আলু", "ta": "உருளைக்கிழங்கு",
        "te": "బంగాళాదుంప", "kn": "ಆಲೂಗಡ್ಡೆ", "ml": "ഉരുളക്കിഴങ്ങ്", "or": "ଆଳୁ",
    },
    "bell_pepper": {
        "en": "Bell Pepper (Capsicum)", "hi": "शिमला मिर्च", "bho": "शिमला मिर्च", "pa": "ਸ਼ਿਮਲਾ ਮਿਰਚ",
        "mr": "ढोबळी मिरची", "gu": "કેપ્સિકમ (શિમલા મરચું)", "bn": "ক্যাপসিকাম (শিমলা মরিচ)", "ta": "குடைமிளகாய்",
        "te": "క్యాప్సికమ్ (సిమ్లా మిర్చి)", "kn": "ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ", "ml": "കാപ്സിക്കം", "or": "ଶିମଲା ଲଙ୍କା",
    },
}

# Disease names across all 12 languages
DISEASE_NAMES: dict[str, dict[str, str]] = {
    "Tomato_Late_blight": {
        "en": "Late Blight", "hi": "लेट ब्लाइट (पछेती झुलसा)", "bho": "पछेती झुलसा (लेट ब्लाइट)",
        "pa": "ਪਛੇਤਾ ਝੁਲਸ ਰੋਗ", "mr": "उशिरा येणारा करपा", "gu": "પાછોતરો સુકારો (લેટ બ્લાઈટ)",
        "bn": "নাবি ধসা রোগ (লেট ব্লাইট)", "ta": "பிற்பகுதி கருகல் நோய்", "te": "లేట్ బ్లైట్ (ఆకు మాడు)",
        "kn": "ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ", "ml": "ലേറ്റ് ബ്ലൈറ്റ് (അഴുകൽ രോഗം)", "or": "ପଛୁଆ ଝାଉଁଳା ରୋଗ",
    },
    "Tomato_Early_blight": {
        "en": "Early Blight", "hi": "अर्ली ब्लाइट (अगेती झुलसा)", "bho": "अगेती झुलसा (अर्ली ब्लाइट)",
        "pa": "ਅਗੇਤਾ ਝੁਲਸ ਰੋਗ", "mr": "लवकर येणारा करपा", "gu": "આગોતરો સુકારો (અર્લી બ્લાઈટ)",
        "bn": "আগাম ধসা রোগ (আর্লি ব্লাইট)", "ta": "முற்பகுதி கருகல் நோய்", "te": "ఎర్లీ బ్లైట్ (ముందస్తు ఆకు మచ్చ)",
        "kn": "ಮುಂಗಡ ಅಂಗಮಾರಿ ರೋಗ", "ml": "ഏർലി ബ്ലൈറ്റ് (ഇലപ്പുള്ളി)", "or": "ଆଗୁଆ ଝାଉଁଳା ରୋଗ",
    },
    "Tomato_Bacterial_spot": {
        "en": "Bacterial Spot", "hi": "बैक्टीरियल स्पॉट (जीवाणु धब्बा)", "bho": "जीवाणु धब्बा रोग",
        "pa": "ਬੈਕਟੀਰੀਅਲ ਧੱਬਾ ਰੋਗ", "mr": "जिवाणूजन्य ठिपके", "gu": "બેક્ટેરિયલ ટપકાંનો રોગ",
        "bn": "ব্যাকটেরিয়াল দাগ রোগ", "ta": "பாக்டீரியா இலைப்புள்ளி", "te": "బ్యాక్టీరియా మచ్చల తెగులు",
        "kn": "ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚುಕ್ಕೆ ರೋಗ", "ml": "ബാക്ടീരിയൽ പുള്ളിരോഗം", "or": "ଜୀବାଣୁ ଦାଗ ରୋଗ",
    },
    "Tomato_Leaf_Mold": {
        "en": "Leaf Mold", "hi": "लीफ मोल्ड (पत्ती फफूंद)", "bho": "पत्ता फफूंदी रोग",
        "pa": "ਪੱਤਾ ਉੱਲੀ ਰੋਗ", "mr": "पानांवरील बुरशी", "gu": "પાનની ફૂગ (લીફ મોલ્ડ)",
        "bn": "পাতার ছত্রাক (লিফ মোল্ড)", "ta": "இலை பூஞ்சணம்", "te": "లీఫ్ మోల్డ్ (ఆకు బూజు)",
        "kn": "ಎಲೆ ಬೂಷ್ಟು ರೋಗ", "ml": "ഇല പൂപ്പൽ രോഗം", "or": "ପତ୍ର ଫିମ୍ପି ରୋଗ",
    },
    "Tomato_Septoria_leaf_spot": {
        "en": "Septoria Leaf Spot", "hi": "सेप्टोरिया लीफ स्पॉट", "bho": "सेप्टोरिया पत्ता धब्बा",
        "pa": "ਸੈਪਟੋਰੀਆ ਪੱਤਾ ਧੱਬਾ", "mr": "सेप्टोरिया पानांवरील ठिपके", "gu": "સેપ્ટોરિયા પાન ટપકાં",
        "bn": "সেপ্টোরিয়া পাতার দাগ", "ta": "செப்டோரியா இலைப்புள்ளி", "te": "సెప్టోరియా ఆకు మచ్చలు",
        "kn": "ಸೆಪ್ಟೋರಿಯಾ ಎಲೆ ಚುಕ್ಕೆ", "ml": "സെപ്റ്റോറിയ ഇലപ്പുള്ളി", "or": "ସେପ୍ଟୋରିଆ ପତ୍ର ଦାଗ",
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "en": "Two-Spotted Spider Mite", "hi": "स्पाइडर माइट (लाल मकड़ी)", "bho": "लाल मकड़ी (स्पाइडर माइट)",
        "pa": "ਮੱਕੜੀ ਕੀੜਾ (ਸਪਾਈਡਰ ਮਾਈਟ)", "mr": "कोळी (स्पायडर माइट)", "gu": "પાન કથીરી (સ્પાઇડર માઇટ)",
        "bn": "লাল মাকড়সা (স্পাইডার মাইট)", "ta": "சிலந்திப் பூச்சி தாக்குதல்", "te": "సాలీడు పురుగు (స్పైడర్ మైట్)",
        "kn": "ನುಸಿ ಹುಳ (ಸ್ಪೈಡರ್ ಮೈಟ್)", "ml": "ചുവന്ന മണ്ഡരി (സ്പൈഡർ മൈറ്റ്)", "or": "ବୁଢ଼ିଆଣୀ ପୋକ (ମାଇଟ୍)",
    },
    "Tomato__Target_Spot": {
        "en": "Target Spot", "hi": "टारगेट स्पॉट", "bho": "टारगेट धब्बा रोग",
        "pa": "ਟਾਰਗੇਟ ਸਪਾਟ ਰੋਗ", "mr": "टार्गेट स्पॉट (वलयांकित ठिपके)", "gu": "ટાર્ગેટ સ્પોટ",
        "bn": "টার্গেট স্পট রোগ", "ta": "டார்கெட் இலைப்புள்ளி", "te": "టార్గెట్ స్పాట్ తెగులు",
        "kn": "ಟಾರ್ಗೆಟ್ ಚುಕ್ಕೆ ರೋಗ", "ml": "ടാർഗെറ്റ് സ്പോട്ട് രോഗം", "or": "ଟାର୍ଗେଟ୍ ଦାଗ ରୋଗ",
    },
    "Tomato__Tomato_mosaic_virus": {
        "en": "Tomato Mosaic Virus", "hi": "टोमेटो मोज़ेक वायरस", "bho": "टमाटर मोज़ेक वायरस",
        "pa": "ਟਮਾਟਰ ਮੋਜ਼ੇਕ ਵਾਇਰਸ", "mr": "टोमॅटो मोझॅक विषाणू", "gu": "ટામેટા મોઝેક વાયરસ",
        "bn": "টমেটো মোজাইক ভাইরাস", "ta": "தக்காளி மொசைக் வைரஸ்", "te": "టమోటా మొజాయిక్ వైరస్",
        "kn": "ಟೊಮೇಟೊ ಮೊಸಾಯಿಕ್ ವೈರಸ್", "ml": "തക്കാളി മൊസൈക് വൈറസ്", "or": "ଟମାଟୋ ମୋଜାଇକ୍ ଭାଇରସ୍",
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "en": "Yellow Leaf Curl Virus", "hi": "येलो लीफ कर्ल वायरस (पत्ता मरोड़)", "bho": "पत्ता मरोड़ वायरस",
        "pa": "ਪੀਲਾ ਪੱਤਾ ਮਰੋੜ ਵਾਇਰਸ", "mr": "पिवळा पान गुंडाळी विषाणू", "gu": "પીળા પાન કોકડવા વાયરસ",
        "bn": "হলুদ পাতা কোঁকড়ানো ভাইরাস", "ta": "மஞ்சள் இலை சுருட்டு வைரஸ்", "te": "పసుపు ఆకు ముడత వైరస్",
        "kn": "ಹಳದಿ ಎಲೆ ಸುರುಳಿ ವೈರಸ್", "ml": "മഞ്ഞ ഇല ചുരുളൽ വൈറസ്", "or": "ହଳଦିଆ ପତ୍ର ମୋଡ଼ା ଭାଇରସ୍",
    },
    "Tomato_healthy": {
        "en": "Healthy Plant", "hi": "स्वस्थ पौधा", "bho": "स्वस्थ पौधा",
        "pa": "ਤੰਦਰੁਸਤ ਪੌਦਾ", "mr": "निरोगी पीक", "gu": "તંદુરસ્ત છોડ",
        "bn": "সুস্থ গাছ", "ta": "ஆரோக்கியமான செடி", "te": "ఆరోగ్యకరమైన మొక్క",
        "kn": "ಆರೋಗ್ಯಕರ ಗಿಡ", "ml": "ആരോഗ്യമുള്ള ചെടി", "or": "ସୁସ୍ଥ ଗଛ",
    },
    "Potato___Early_blight": {
        "en": "Early Blight", "hi": "अर्ली ब्लाइट (अगेती झुलसा)", "bho": "आलू के अगेती झुलसा",
        "pa": "ਆਲੂ ਦਾ ਅਗੇਤਾ ਝੁਲਸ", "mr": "बटाट्यावरील लवकर येणारा करपा", "gu": "બટાકાનો આગોતરો સુકારો",
        "bn": "আলুর আগাম ধসা রোগ", "ta": "உருளை முற்பகுதி கருகல்", "te": "బంగాళాదుంప ఎర్లీ బ్లైట్",
        "kn": "ಆಲೂಗಡ್ಡೆ ಮುಂಗಡ ಅಂಗಮಾರಿ", "ml": "ഉരുളക്കിഴങ്ങ് ഏർലി ബ്ലൈറ്റ്", "or": "ଆଳୁ ଆଗୁଆ ଝାଉଁଳା",
    },
    "Potato___Late_blight": {
        "en": "Late Blight", "hi": "लेट ब्लाइट (पछेती झुलसा)", "bho": "आलू के पछेती झुलसा",
        "pa": "ਆਲੂ ਦਾ ਪਛੇਤਾ ਝੁਲਸ", "mr": "बटाट्यावरील उशिरा येणारा करपा", "gu": "બટાકાનો પાછોતરો સુકારો",
        "bn": "আলুর নাবি ধসা রোগ", "ta": "உருளை பிற்பகுதி கருகல்", "te": "బంగాళాదుంప లేట్ బ్లైట్",
        "kn": "ಆಲೂಗಡ್ಡೆ ತಡವಾದ ಅಂಗಮಾರಿ", "ml": "ഉരുളക്കിഴങ്ങ് ലേറ്റ് ബ്ലൈറ്റ്", "or": "ଆଳୁ ପଛୁଆ ଝାଉଁଳା",
    },
    "Potato___healthy": {
        "en": "Healthy Plant", "hi": "स्वस्थ पौधा", "bho": "स्वस्थ पौधा",
        "pa": "ਤੰਦਰੁਸਤ ਪੌਦਾ", "mr": "निरोगी पीक", "gu": "તંદુરસ્ત છોડ",
        "bn": "সুস্থ গাছ", "ta": "ஆரோக்கியமான செடி", "te": "ఆరోగ్యకరమైన మొక్క",
        "kn": "ಆರೋಗ್ಯಕರ ಗಿಡ", "ml": "ആരോഗ്യമുള്ള ചെടി", "or": "ସୁସ୍ଥ ଗଛ",
    },
    "Pepper__bell___Bacterial_spot": {
        "en": "Bacterial Spot", "hi": "बैक्टीरियल स्पॉट (जीवाणु धब्बा)", "bho": "मिर्च के जीवाणु धब्बा",
        "pa": "ਸ਼ਿਮਲਾ ਮਿਰਚ ਬੈਕਟੀਰੀਅਲ ਧੱਬਾ", "mr": "ढोबळी मिरचीवरील जिवाणू ठिपके", "gu": "કેપ્સિકમ બેક્ટેરિયલ ટપકાં",
        "bn": "ক্যাপসিকাম ব্যাকটেরিয়াল দাগ", "ta": "குடைமிளகாய் பாக்டீரியா புள்ளி", "te": "క్యాప్సికమ్ బ్యాక్టీరియా మచ్చలు",
        "kn": "ಮೆಣಸಿನಕಾಯಿ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚುಕ್ಕೆ", "ml": "കാപ്സിക്കം ബാക്ടീരിയൽ പുള്ളി", "or": "ଶିମଲା ଲଙ୍କା ଜୀବାଣୁ ଦାଗ",
    },
    "Pepper__bell___healthy": {
        "en": "Healthy Plant", "hi": "स्वस्थ पौधा", "bho": "स्वस्थ पौधा",
        "pa": "ਤੰਦਰੁਸਤ ਪੌਦਾ", "mr": "निरोगी पीक", "gu": "તંદુરસ્ત છોડ",
        "bn": "সুস্থ গাছ", "ta": "ஆரோக்கியமான செடி", "te": "ఆరోగ్యకరమైన మొక్క",
        "kn": "ಆರೋಗ್ಯಕರ ಗಿಡ", "ml": "ആരോഗ്യമുള്ള ചെടി", "or": "ସୁସ୍ଥ ଗଛ",
    },
}

CATEGORY_LABELS: dict[str, dict[str, str]] = {
    "fungal": {
        "en": "Fungal Disease", "hi": "फफूंद जनित रोग", "bho": "फफूंद से होखे वाला रोग", "pa": "ਉੱਲੀ ਵਾਲਾ ਰੋਗ",
        "mr": "बुरशीजन्य रोग", "gu": "ફૂગજન્ય રોગ", "bn": "ছত্রাকজনিত রোগ", "ta": "பூஞ்சை நோய்",
        "te": "శిలీంధ్ర తెగులు", "kn": "ಶಿಲೀಂಧ್ರ ರೋಗ", "ml": "ഫംഗസ് രോഗം", "or": "କବକ ଜନିତ ରୋଗ",
    },
    "bacterial": {
        "en": "Bacterial Disease", "hi": "जीवाणु जनित रोग", "bho": "जीवाणु से होखे वाला रोग", "pa": "ਬੈਕਟੀਰੀਆ ਰੋਗ",
        "mr": "जिवाणूजन्य रोग", "gu": "બેક્ટેરિયલ રોગ", "bn": "ব্যাকটেরিয়াজনিত রোগ", "ta": "பாக்டீரியா நோய்",
        "te": "బ్యాక్టీరియా తెగులు", "kn": "ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗ", "ml": "ബാക്ടീരിയ രോഗം", "or": "ଜୀବାଣୁ ଜନିତ ରୋଗ",
    },
    "viral": {
        "en": "Viral Disease", "hi": "वायरस जनित रोग", "bho": "वायरस से होखे वाला रोग", "pa": "ਵਾਇਰਸ ਰੋਗ",
        "mr": "विषाणूजन्य रोग", "gu": "વાયરસજન્ય રોગ", "bn": "ভাইরাসজনিত রোগ", "ta": "வைரஸ் நோய்",
        "te": "వైరస్ తెగులు", "kn": "ವೈರಸ್ ರೋಗ", "ml": "വൈറസ് രോഗം", "or": "ଭାଇରସ୍ ଜନିତ ରୋଗ",
    },
    "pest": {
        "en": "Pest Damage", "hi": "कीट प्रकोप", "bho": "कीड़ा के हमला", "pa": "ਕੀੜਿਆਂ ਦਾ ਹਮਲਾ",
        "mr": "कीड प्रादुर्भाव", "gu": "જીવાતનો ઉપદ્રવ", "bn": "পোকামাকড়ের আক্রমণ", "ta": "பூச்சி தாக்குதல்",
        "te": "పురుగుల దాడి", "kn": "ಕೀಟ ಬಾಧೆ", "ml": "കീടബാധ", "or": "ପୋକ ଆକ୍ରମଣ",
    },
    "healthy": {
        "en": "Healthy", "hi": "स्वस्थ", "bho": "स्वस्थ", "pa": "ਤੰਦਰੁਸਤ",
        "mr": "निरोगी", "gu": "તંદુરસ્ત", "bn": "সুস্থ", "ta": "ஆரோக்கியம்",
        "te": "ఆరోగ్యంగా ఉంది", "kn": "ಆರೋಗ್ಯಕರ", "ml": "ആരോഗ്യമുള്ളത്", "or": "ସୁସ୍ଥ",
    },
}

DISCLAIMERS: dict[str, str] = {
    "en": "AI analysis is an initial screening assessment, not a guaranteed diagnosis. Always consult your local agricultural expert or Krishi Vigyan Kendra (KVK) before applying pesticides or chemical treatments.",
    "hi": "यह AI विश्लेषण केवल प्रारंभिक जांच है, पक्का निदान नहीं। किसी भी कीटनाशक या रासायनिक दवा का छिड़काव करने से पहले अपने स्थानीय कृषि विशेषज्ञ या कृषि विज्ञान केंद्र (KVK) से सलाह अवश्य लें।",
    "bho": "ई AI जांच खाली शुरुआती जानकारी ह, पक्का जांच ना। कवनो दवाई भा कीटनाशक डाले से पहिले अपना नजदीकी कृषि विशेषज्ञ भा कृषि विज्ञान केंद्र (KVK) से सलाह जरूर लीं।",
    "pa": "ਇਹ AI ਵਿਸ਼ਲੇਸ਼ਣ ਸਿਰਫ ਸ਼ੁਰੂਆਤੀ ਜਾਂਚ ਹੈ, ਪੱਕਾ ਨਿਦਾਨ ਨਹੀਂ। ਕੋਈ ਵੀ ਕੀਟਨਾਸ਼ਕ ਜਾਂ ਰਸਾਇਣਕ ਦਵਾਈ ਵਰਤਣ ਤੋਂ ਪਹਿਲਾਂ ਆਪਣੇ ਸਥਾਨਕ ਖੇਤੀਬਾੜੀ ਮਾਹਿਰ ਜਾਂ KVK ਨਾਲ ਸਲਾਹ ਕਰੋ।",
    "mr": "हे AI विश्लेषण फक्त प्राथमिक तपासणी आहे, अंतिम निदान नाही. कोणतेही कीटकनाशक किंवा रासायनिक औषध वापरण्यापूर्वी स्थानिक कृषी तज्ञ किंवा KVK चा सल्ला घ्या.",
    "gu": "આ AI વિશ્લેષણ માત્ર પ્રાથમિક તપાસ છે, ચોક્કસ નિદાન નથી. કોઈપણ જંતુનાશક કે રાસાયણિક દવા વાપરતા પહેલા સ્થાનિક કૃષિ નિષ્ણાત અથવા KVK ની સલાહ લો.",
    "bn": "এই AI বিশ্লেষণটি শুধুমাত্র প্রাথমিক মূল্যায়ন, নিশ্চিত রোগ নির্ণয় নয়। যেকোনো কীটনাशक বা রাসায়নিক ব্যবহারের আগে স্থানীয় কৃষি বিশেষজ্ঞ বা KVK-এর পরামর্শ নিন।",
    "ta": "இந்த AI பகுப்பாய்வு ஒரு ஆரம்ப மதிப்பீடு மட்டுமே, உறுதியான நோயறிதல் அல்ல. பூச்சிக்கொல்லிகள் அல்லது ரசாயனங்களைப் பயன்படுத்துவதற்கு முன்பு உள்ளூர் வேளாண் நிபுணர் அல்லது KVK ஐ அணுகவும்.",
    "te": "ఈ AI విశ్లేషణ ప్రాథమిక అంచనా మాత్రమే, ఖచ్చితమైన నిర్ధారణ కాదు. పురుగుమందులు లేదా రసాయనాలను వాడే ముందు స్థానిక వ్యవసాయ నిపుణుడు లేదా KVK సలహా తీసుకోండి.",
    "kn": "ಈ AI ವಿಶ್ಲೇಷಣೆಯು ಪ್ರಾಥಮಿಕ ಮೌಲ್ಯಮಾಪನ ಮಾತ್ರ, ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ಕೀಟನಾಶಕ ಅಥವಾ ರಾಸಾಯನಿಕಗಳನ್ನು ಬಳಸುವ ಮೊದಲು ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರು ಅಥವಾ KVK ಸಲಹೆ ಪಡೆಯಿರಿ.",
    "ml": "ഈ AI വിശകലനം പ്രാഥമിക വിലയിരുത്തൽ മാത്രമാണ്, ഉറപ്പായ രോഗനിർണയമല്ല. കീടനാശിനികളോ രാസവസ്തുക്കളോ ഉപയോഗിക്കുന്നതിന് മുമ്പ് പ്രാദേശിക കാർഷിക വിദഗ്ധനെയോ KVK-യെയോ സമീപിക്കുക.",
    "or": "ଏହି AI ବିଶ୍ଳେଷଣ କେବଳ ପ୍ରାଥମିକ ଆକଳନ ଅଟେ, ନିଶ୍ଚିତ ରୋଗ ନିର୍ଣ୍ଣୟ ନୁହେଁ। କୌଣସି କୀଟନାଶକ ବା ରାସାୟନିକ ପ୍ରୟୋଗ କରିବା ପୂର୍ବରୁ ସ୍ଥାନୀୟ କୃଷି ବିଶେଷଜ୍ଞ କିମ୍ବା KVK ଙ୍କ ପରାମର୍ଶ ନିଅନ୍ତୁ।",
}

DISEASE_PROFILES: dict[str, dict[str, Any]] = {
    "Tomato_Late_blight": {
        "crop_key": "tomato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Late blight is a fast-spreading fungal-like disease (Phytophthora infestans) that thrives in cool, humid, and rainy weather.",
            "hi": "लेट ब्लाइट (पछेती झुलसा) एक तेजी से फैलने वाला फफूंद-जैसा रोग है जो ठंडे, नम और बारिश वाले मौसम में टमाटर की फसल को जल्दी नुकसान पहुंचाता है।",
        },
        "symptoms": {
            "en": [
                "Irregular dark brown or water-soaked patches on leaf margins and tips.",
                "White fuzzy growth on the underside of leaves during humid mornings.",
                "Rapid browning, curling, and drying of foliage and stems.",
            ],
            "hi": [
                "पत्तियों के किनारों पर गहरे भूरे या पानी से भीगे जैसे काले धब्बे।",
                "सुबह की नमी में पत्तियों के नीचे सफेद फफूंद जैसी परत दिख सकती है।",
                "प्रभावित पत्तियां और टहनियां तेजी से सूखकर झुलसने लगती हैं।",
            ],
        },
        "causes": {
            "en": [
                "Oomycete pathogen Phytophthora infestans spreading via wind and rain splash.",
                "Cool temperatures (15–22°C) combined with high humidity above 80%.",
                "Dense canopy with poor airflow and prolonged leaf wetness.",
            ],
            "hi": [
                "फाइटोफ्थोरा इन्फेस्टन्स नामक फफूंद-जैसा रोगाणु जो हवा और बारिश के छींटों से फैलता है।",
                "ठंडा मौसम (15–22°C) और 80% से अधिक नमी।",
                "पौधों का बहुत घना होना और पत्तियों का लंबे समय तक गीला रहना।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Immediately prune and destroy (do not compost) heavily infected leaves and stems.",
                "Improve airflow by staking plants and widening spacing where possible.",
                "Consult local experts about preventive copper-based organic sprays permitted for your region.",
            ],
            "hi": [
                "संक्रमित पत्तियों और टहनियों को तुरंत हटाकर खेत से दूर नष्ट करें (खाद में न डालें)।",
                "पौधों को सहारा (स्टेकिंग) दें ताकि हवा और धूप अंदर तक पहुंचे।",
                "स्थानीय कृषि विशेषज्ञ की सलाह से जैविक/कॉपर आधारित सुरक्षात्मक छिड़काव पर विचार करें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Have the disease confirmed by an agronomist or KVK before spraying.",
                "Experts commonly recommend registered protective or systemic fungicides (e.g., copper-based or Mancozeb/Azoxystrobin-class products) following the exact label dose and pre-harvest interval.",
                "Always wear protective gloves and a mask when mixing or spraying.",
            ],
            "hi": [
                "छिड़काव से पहले स्थानीय कृषि विशेषज्ञ या KVK से रोग की पुष्टि अवश्य कराएं।",
                "विशेषज्ञ आमतौर पर मौसम के अनुसार प्रमाणित फफूंदनाशक (जैसे कॉपर-आधारित या मैंकोज़ेब वर्ग की दवाएं) लेबल पर लिखी मात्रा और सुरक्षा अंतराल के साथ सुझाते हैं।",
                "दवा मिलाते और छिड़कते समय दस्ताने और मास्क का उपयोग करें।",
            ],
        },
        "prevention": {
            "en": [
                "Switch from overhead sprinkler watering to drip or base irrigation.",
                "Irrigate in the morning so foliage dries before nightfall.",
                "Use disease-free seedlings and rotate away from tomato/potato for 2–3 seasons.",
            ],
            "hi": [
                "ऊपर से फव्वारा सिंचाई की बजाय ड्रिप या जड़ में सिंचाई करें।",
                "सिंचाई सुबह करें ताकि शाम तक पत्तियां सूख जाएं।",
                "स्वस्थ प्रमाणित पौध का उपयोग करें और 2–3 साल फसल चक्र अपनाएं।",
            ],
        },
        "precautions": {
            "en": [
                "Inspect nearby tomato and potato fields because spores travel quickly on wind.",
                "Do not walk through wet fields to avoid spreading spores on clothes or tools.",
                "Re-scan new leaves after 3–5 days during humid spells.",
            ],
            "hi": [
                "आसपास के आलू और टमाटर के खेतों की भी जांच करें क्योंकि यह रोग हवा से फैलता है।",
                "गीले खेत में जाने से बचें ताकि कपड़ों या औजारों से रोग न फैले।",
                "नमी वाले मौसम में हर 3–5 दिन में नई पत्तियों की दोबारा जांच करें।",
            ],
        },
    },
    "Tomato_Early_blight": {
        "crop_key": "tomato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Early blight (Alternaria solani) is a common fungal disease causing target-like brown spots starting on older lower leaves.",
            "hi": "अर्ली ब्लाइट (अगेती झुलसा) एक आम फफूंद रोग है जो पहले नीचे की पुरानी पत्तियों पर छल्लेदार भूरे धब्बों के रूप में दिखाई देता है।",
        },
        "symptoms": {
            "en": [
                "Brown spots with concentric rings ('bullseye' pattern) on older lower leaves.",
                "Yellow halo surrounding the dark lesions.",
                "Gradual yellowing and dropping of lower leaves upward.",
            ],
            "hi": [
                "पुरानी निचली पत्तियों पर गोल-गोल छल्लों (टारगेट जैसे) वाले भूरे धब्बे।",
                "धब्बों के चारों ओर पीला घेरा दिखाई देना।",
                "प्रभावित पत्तियां पीली होकर नीचे से ऊपर की ओर झड़ने लगती हैं।",
            ],
        },
        "causes": {
            "en": [
                "Fungus Alternaria solani surviving in old crop debris and soil.",
                "Warm temperatures (24–29°C) with frequent dew, humidity, or splash irrigation.",
                "Stressed or nutrient-deficient plants (especially low nitrogen or potassium).",
            ],
            "hi": [
                "अल्टरनेरिया सोलानाई नामक फफूंद जो पुरानी फसल के अवशेषों और मिट्टी में रहती है।",
                "गर्म और नम मौसम (24–29°C) तथा बार-बार ओस या पानी के छींटे पड़ना।",
                "पौधों में पोषक तत्वों (विशेषकर नाइट्रोजन और पोटाश) की कमी।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Prune and safely remove lower yellowing/spotted leaves to slow spread.",
                "Apply mulch (straw or dry grass) around the base to stop soil splash onto leaves.",
                "Use balanced compost/vermicompost and ask experts about neem or Trichoderma bio-controls.",
            ],
            "hi": [
                "फैलाव रोकने के लिए नीचे की पीली और धब्बेदार पत्तियों को तोड़कर हटा दें।",
                "जड़ के पास पुआल या सूखी घास की मल्चिंग करें ताकि मिट्टी के छींटे पत्तियों पर न पड़ें।",
                "संतुलित गोबर/वर्मीकम्पोस्ट दें और विशेषज्ञ से नीम या ट्राइकोडर्मा जैव-उपचार के बारे में पूछें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Confirm with your local agricultural advisor before applying any fungicide.",
                "Registered protectant fungicides (e.g., Mancozeb or Chlorothalonil class) are commonly recommended in rotation to prevent resistance.",
                "Follow label instructions strictly, including waiting periods before harvest.",
            ],
            "hi": [
                "कोई भी फफूंदनाशक डालने से पहले कृषि विशेषज्ञ से सलाह जरूर लें।",
                "विशेषज्ञ आमतौर पर प्रतिरोधक क्षमता से बचने के लिए प्रमाणित फफूंदनाशकों (जैसे मैंकोज़ेब या क्लोरोथैलोनिल वर्ग) का बारी-बारी से उपयोग सुझाते हैं।",
                "दवा की मात्रा और तुड़ाई से पहले के सुरक्षा अंतराल (PHI) का पालन करें।",
            ],
        },
        "prevention": {
            "en": [
                "Clear all previous crop debris from the field after harvest.",
                "Maintain proper plant spacing and stake tomato vines off the ground.",
                "Rotate crops with non-solanaceous plants (beans, maize, marigold) every 2–3 years.",
            ],
            "hi": [
                "कटाई के बाद पुरानी फसल के अवशेषों को खेत से साफ कर दें।",
                "पौधों के बीच उचित दूरी रखें और बेलों को सहारे से ऊपर बांधें।",
                "हर 2–3 साल में मक्का, दलहन या गैर-सब्जी फसल के साथ फसल चक्र अपनाएं।",
            ],
        },
        "precautions": {
            "en": [
                "Monitor older leaves weekly after rain or heavy dew.",
                "Keep fertilizer balanced to avoid weak, stressed foliage.",
                "Do not water leaves late in the evening.",
            ],
            "hi": [
                "बारिश या भारी ओस के बाद पुरानी पत्तियों की हर हफ्ते जांच करें।",
                "संतुलित खाद दें ताकि पौधे मजबूत रहें।",
                "शाम के समय पत्तियों पर पानी न छिड़कें।",
            ],
        },
    },
    "Tomato_Bacterial_spot": {
        "crop_key": "tomato",
        "category": "bacterial",
        "is_healthy": False,
        "summary": {
            "en": "Bacterial spot (Xanthomonas spp.) causes dark water-soaked lesions on leaves and raised scabby spots on fruits.",
            "hi": "बैक्टीरियल स्पॉट (जीवाणु धब्बा) में पत्तियों पर छोटे काले पानी जैसे धब्बे और गंभीर स्थिति में फलों पर भी खुरदुरे दाग बन जाते हैं।",
        },
        "symptoms": {
            "en": [
                "Small, irregular dark brown to black spots on leaves, sometimes with yellow halos.",
                "Leaves may look scorched, ragged, and drop prematurely.",
                "Raised, scabby dark spots can appear on green fruits.",
            ],
            "hi": [
                "पत्तियों पर छोटे, गहरे भूरे या काले धब्बे जिनके किनारे पीले हो सकते हैं।",
                "ज्यादा संक्रमण में पत्तियां जली हुई सी दिखती हैं और गिर जाती हैं।",
                "कच्चे फलों पर छोटे उभरे हुए खुरदुरे दाग दिख सकते हैं।",
            ],
        },
        "causes": {
            "en": [
                "Bacteria spread via contaminated seeds, rain splash, wind, and wet handling tools.",
                "Warm, wet, and humid conditions rapidly accelerate infection.",
            ],
            "hi": [
                "जीवाणु संक्रमित बीज, बारिश के छींटों, हवा और गीले औजारों के जरिए फैलता है।",
                "गर्म, गीला और नम मौसम इस रोग को तेजी से बढ़ाता है।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Avoid touching or pruning plants when leaves are wet.",
                "Remove severely infected leaves and disinfect pruning scissors after use.",
                "Consult local advisors regarding approved copper-based organic bactericides.",
            ],
            "hi": [
                "गीले पौधों को छूने या छंटाई करने से बचें।",
                "ज्यादा खराब पत्तियों को हटा दें और कैंची/औजारों को साफ करें।",
                "विशेषज्ञ की सलाह से प्रमाणित कॉपर आधारित जैविक सुरक्षा पर विचार करें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Chemical control of bacteria is limited; early prevention and sanitation matter most.",
                "Local agricultural officers may advise registered copper hydroxide bactericides following strict safety labels.",
                "Never mix unverified chemicals or exceed recommended doses.",
            ],
            "hi": [
                "जीवाणु रोगों में रासायनिक दवाओं का असर सीमित होता है, इसलिए रोकथाम और सफाई सबसे जरूरी है।",
                "स्थानीय कृषि अधिकारी लेबल निर्देशों के अनुसार कॉपर हाइड्रॉक्साइड जैसे प्रमाणित उपाय सुझा सकते हैं।",
                "बिना सलाह के दवाएं आपस में न मिलाएं।",
            ],
        },
        "prevention": {
            "en": [
                "Use certified disease-free seeds and healthy nursery transplants.",
                "Avoid overhead watering and keep rows well spaced.",
                "Rotate away from peppers and tomatoes for 2–3 years.",
            ],
            "hi": [
                "प्रमाणित रोग-मुक्त बीज और स्वस्थ पौध का ही इस्तेमाल करें।",
                "फव्वारा सिंचाई की जगह जड़ में सिंचाई करें।",
                "टमाटर और मिर्च के बाद 2–3 साल अन्य फसल लगाएं।",
            ],
        },
        "precautions": {
            "en": [
                "Wash hands and tools between field plots.",
                "Do not save seeds from infected plants.",
                "Check new shoots weekly during rainy months.",
            ],
            "hi": [
                "एक खेत से दूसरे खेत में जाने पर हाथ और औजार धो लें।",
                "संक्रमित पौधों से अगले सीजन के लिए बीज न रखें।",
                "बरसात में नई टहनियों की हर सप्ताह जांच करें।",
            ],
        },
    },
    "Tomato_Leaf_Mold": {
        "crop_key": "tomato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Leaf mold (Passalora fulva) develops mainly under high humidity (>85%), common in polyhouses and dense tomato plantings.",
            "hi": "लीफ मोल्ड (पत्ती फफूंद) मुख्य रूप से अधिक नमी (85% से ऊपर) में होता है, खासकर पॉलीहाउस या घनी रोपाई वाले खेतों में।",
        },
        "symptoms": {
            "en": [
                "Pale green or yellow spots on the upper surface of older leaves.",
                "Olive-green to velvety gray-brown mold growth directly on the underside.",
                "Leaves may curl, wither, and hang down without dropping right away.",
            ],
            "hi": [
                "पुरानी पत्तियों की ऊपरी सतह पर हल्के हरे या पीले धब्बे।",
                "पत्तियों के निचली तरफ जैतून-हरे या मखमली भूरे रंग की फफूंद।",
                "पत्तियां मुड़कर मुरझा सकती हैं।",
            ],
        },
        "causes": {
            "en": [
                "High humidity, poor ventilation, and warm temperatures (22–26°C).",
                "Fungal spores carried by air currents, clothing, and leftover greenhouse debris.",
            ],
            "hi": [
                "अधिक नमी, हवा की कमी और मध्यम गर्म तापमान (22–26°C)।",
                "फफूंद के बीजाणु हवा, कपड़ों और पुराने अवशेषों से फैलते हैं।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Increase airflow immediately by opening polyhouse vents and pruning dense lower foliage.",
                "Remove infected leaves carefully into a bag so spores don't scatter.",
                "Keep foliage dry by watering only at soil level in the morning.",
            ],
            "hi": [
                "पॉलीहाउस या खेत में हवा का संचार तुरंत बढ़ाएं और नीचे की घनी पत्तियां छांट दें।",
                "संक्रमित पत्तियों को सावधानी से थैली में रखकर हटाएं।",
                "सुबह केवल मिट्टी में पानी दें ताकि पत्तियां सूखी रहें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Consult a local agricultural expert for confirmation before spraying.",
                "Where humidity cannot be lowered, advisors may suggest registered broad-spectrum fungicides per label guidelines.",
            ],
            "hi": [
                "छिड़काव से पहले स्थानीय कृषि विशेषज्ञ से रोग की पुष्टि करें।",
                "नमी कम न हो पाने पर विशेषज्ञ लेबल निर्देशों के अनुसार प्रमाणित फफूंदनाशक सुझा सकते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Keep greenhouse relative humidity below 80% with ventilation.",
                "Choose resistant tomato hybrids where available.",
                "Sanitize polyhouse structures and stakes between crops.",
            ],
            "hi": [
                "पॉलीहाउस में वेंटिलेशन से नमी 80% से कम रखने की कोशिश करें।",
                "रोग-प्रतिरोधी टमाटर की किस्मों का चुनाव करें।",
                "हर फसल के बाद पॉलीहाउस और बांस/तार साफ करें।",
            ],
        },
        "precautions": {
            "en": [
                "Regularly inspect the underside of lower leaves.",
                "Avoid crowding plants too closely.",
            ],
            "hi": [
                "नीचे की पत्तियों की उलटी तरफ नियमित रूप से देखते रहें।",
                "पौधों को बहुत पास-पास न लगाएं।",
            ],
        },
    },
    "Tomato_Septoria_leaf_spot": {
        "crop_key": "tomato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Septoria leaf spot creates numerous small circular spots with gray centers and dark borders, mainly attacking leaves.",
            "hi": "सेप्टोरिया लीफ स्पॉट में पुरानी पत्तियों पर बहुत से छोटे गोल धब्बे बनते हैं जिनका बीच का हिस्सा स्लेटी और किनारा गहरा होता है।",
        },
        "symptoms": {
            "en": [
                "Many small circular spots (2–3 mm) with dark brown borders and gray/tan centers.",
                "Tiny black dots (fungal fruiting bodies) sometimes visible in spot centers.",
                "Yellowing and heavy defoliation starting from the bottom of the plant.",
            ],
            "hi": [
                "छोटे गोल धब्बे (2–3 मिमी) जिनके किनारे गहरे भूरे और बीच का हिस्सा हल्का स्लेटी होता है।",
                "धब्बों के बीच बारीक काले बिंदु दिख सकते हैं।",
                "नीचे से पत्तियां पीली होकर तेजी से झड़ने लगती हैं।",
            ],
        },
        "causes": {
            "en": [
                "Fungus Septoria lycopersici overwintering on crop debris and weeds.",
                "Warm, wet weather and splashing water from rain or overhead irrigation.",
            ],
            "hi": [
                "सेप्टोरिया लाइकोपर्सिकी फफूंद जो पुराने पौधों के अवशेष और खरपतवार पर जीवित रहती है।",
                "गर्म, नम मौसम और बारिश या ऊपर से सिंचाई के पानी के छींटे।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Prune and destroy infected lower leaves early.",
                "Apply clean organic mulch beneath plants to prevent soil splash.",
                "Control nearby weeds in the tomato family.",
            ],
            "hi": [
                "प्रभावित निचली पत्तियों को शुरुआती अवस्था में ही तोड़कर नष्ट करें।",
                "मिट्टी के छींटे रोकने के लिए पौधों के नीचे सूखी घास/पुआल की मल्चिंग करें।",
                "खेत के आसपास के खरपतवार साफ रखें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Seek local KVK/expert advice before spraying.",
                "Protective fungicides registered for tomato leaf spots are typically advised on a weather-dependent schedule.",
            ],
            "hi": [
                "छिड़काव से पहले KVK या कृषि विशेषज्ञ से सलाह लें।",
                "विशेषज्ञ मौसम के अनुसार टमाटर के लीफ स्पॉट हेतु प्रमाणित फफूंदनाशक सुझाते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Rotate crops for at least 2–3 seasons.",
                "Use drip irrigation and keep foliage dry.",
                "Remove all plant residues after harvest.",
            ],
            "hi": [
                "कम से कम 2–3 सीजन का फसल चक्र अपनाएं।",
                "ड्रिप सिंचाई अपनाएं और पत्तियों को गीला होने से बचाएं।",
                "फसल खत्म होने पर अवशेष साफ कर दें।",
            ],
        },
        "precautions": {
            "en": [
                "Check lower foliage first after rainstorms.",
                "Avoid working in the crop while leaves are wet.",
            ],
            "hi": [
                "बारिश के बाद सबसे पहले नीचे की पत्तियों की जांच करें।",
                "गीली फसल में काम करने से बचें।",
            ],
        },
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "crop_key": "tomato",
        "category": "pest",
        "is_healthy": False,
        "summary": {
            "en": "Two-spotted spider mites are tiny sap-sucking pests that thrive in hot, dry, dusty conditions and cause stippled yellow leaves.",
            "hi": "स्पाइडर माइट (दो-धब्बे वाली लाल मकड़ी) एक बहुत छोटा रस चूसने वाला कीट है जो गर्म, सूखे और धूल भरे मौसम में तेजी से बढ़ता है।",
        },
        "symptoms": {
            "en": [
                "Tiny yellow or pale speckling (stippling) across the upper leaf surface.",
                "Leaves turn dry, bronze, or curled in heavy infestations.",
                "Very fine silky webbing underneath leaves or between stems.",
            ],
            "hi": [
                "पत्तियों की ऊपरी सतह पर बारीक पीले-सफेद बिंदु (दाने जैसे निशान)।",
                "अधिक प्रकोप में पत्तियां पीली, तांबे जैसी या सूखकर मुड़ जाती हैं।",
                "पत्तियों के नीचे बारीक मकड़ी का जाला दिखाई दे सकता है।",
            ],
        },
        "causes": {
            "en": [
                "Hot, dry weather and dusty field edges encourage rapid mite outbreaks.",
                "Excessive broad-spectrum pesticide use can kill beneficial natural predators.",
            ],
            "hi": [
                "गर्म और सूखा मौसम तथा खेत के किनारे की धूल मकड़ियों की संख्या बढ़ाती है।",
                "अंधाधुंध कीटनाशकों से मित्र कीट (जो मकड़ी खाते हैं) मर जाते हैं।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Rinse the underside of leaves gently with a stream of clean water to dislodge mites.",
                "Remove heavily webbed leaves and reduce dust near borders.",
                "Ask an advisor about neem-based botanical sprays or biological control (predatory mites).",
            ],
            "hi": [
                "पत्तियों की निचली सतह को साफ पानी की हल्की धार से धोएं।",
                "अधिक जाले वाली पत्तियों को हटा दें और खेत के आसपास धूल कम रखें।",
                "विशेषज्ञ की सलाह से नीम-आधारित जैविक छिड़काव का उपयोग करें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Ordinary insecticides often fail against mites and can worsen outbreaks.",
                "Consult a local agricultural expert for a targeted, registered miticide/acaricide with strict label compliance.",
            ],
            "hi": [
                "सामान्य कीटनाशक अक्सर मकड़ी (माइट) पर काम नहीं करते और समस्या बढ़ा सकते हैं।",
                "केवल कृषि विशेषज्ञ की सलाह से प्रमाणित मकड़ी-नाशक (एकेरिसाइड) का प्रयोग करें।",
            ],
        },
        "prevention": {
            "en": [
                "Maintain steady soil moisture to prevent heat and drought stress.",
                "Inspect undersides of leaves weekly during hot dry spells.",
                "Preserve natural predators by avoiding unnecessary sprays.",
            ],
            "hi": [
                "खेत में उचित नमी बनाए रखें ताकि पौधे सूखे के तनाव में न आएं।",
                "गर्मी में हर सप्ताह पत्तियों की उलटी तरफ जांच करें।",
                "अनावश्यक कीटनाशक छिड़कने से बचें ताकि मित्र कीट बचे रहें।",
            ],
        },
        "precautions": {
            "en": [
                "Always check the leaf underside with a magnifying lens if stippling appears.",
                "Treat field edges early where dusty winds enter.",
            ],
            "hi": [
                "पत्तियों पर पीले बिंदु दिखते ही निचली सतह की ध्यान से जांच करें।",
                "खेत के किनारों पर पहले नजर रखें।",
            ],
        },
    },
    "Tomato__Target_Spot": {
        "crop_key": "tomato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Target spot (Corynespora cassiicola) produces ring-like brown lesions on leaves, stems, and fruits in warm humid climates.",
            "hi": "टारगेट स्पॉट एक फफूंद रोग है जो गर्म और नम मौसम में पत्तियों, तनों और फलों पर गोल छल्लेदार भूरे धब्बे पैदा करता है।",
        },
        "symptoms": {
            "en": [
                "Small brown circular lesions that expand with concentric target-like rings.",
                "Yellow halo may surround older lesions.",
                "Severe infection causes premature leaf drop and fruit blemishes.",
            ],
            "hi": [
                "पत्तियों पर छोटे भूरे गोल धब्बे जो बढ़कर छल्लेदार (टारगेट जैसे) बन जाते हैं।",
                "पुराने धब्बों के आसपास पीला घेरा दिखाई देना।",
                "ज्यादा संक्रमण में पत्तियां गिर जाती हैं और फलों पर भी दाग पड़ते हैं।",
            ],
        },
        "causes": {
            "en": [
                "Fungus Corynespora cassiicola thriving in warm (20–28°C), humid weather.",
                "Prolonged leaf wetness and poor canopy airflow.",
            ],
            "hi": [
                "कोरिनिस्पोरा कैसिकोला नामक फफूंद जो गर्म और नम (20–28°C) मौसम में पनपती है।",
                "पत्तियों का लंबे समय तक गीला रहना और हवा का कम संचार।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Prune affected foliage and lower branches to boost airflow.",
                "Keep soil covered with mulch and avoid overhead sprinklers.",
                "Clear all crop debris at season end.",
            ],
            "hi": [
                "प्रभावित पत्तियों और निचली शाखाओं की छंटाई करें ताकि हवा आ सके।",
                "मल्चिंग करें और फव्वारा सिंचाई से बचें।",
                "सीजन समाप्त होने पर फसल के अवशेष साफ करें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Have the infection verified by an agronomist (it closely resembles Early Blight).",
                "Experts may recommend registered fungicides rotated by mode of action per label guidelines.",
            ],
            "hi": [
                "कृषि विशेषज्ञ से पुष्टि कराएं क्योंकि यह अर्ली ब्लाइट जैसा दिख सकता है।",
                "विशेषज्ञ लेबल के अनुसार प्रमाणित फफूंदनाशक सुझा सकते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Provide generous spacing and proper staking.",
                "Water at the base in the early morning.",
                "Rotate away from tomato/eggplant crops.",
            ],
            "hi": [
                "पौधों के बीच पर्याप्त दूरी रखें और सहारा दें।",
                "सुबह केवल जड़ के पास पानी दें।",
                "टमाटर व बैंगन कुल की फसलों के साथ फसल चक्र अपनाएं।",
            ],
        },
        "precautions": {
            "en": [
                "Monitor both leaves and developing fruits during humid weeks.",
                "Sanitize tools regularly.",
            ],
            "hi": [
                "नमी वाले हफ्तों में पत्तियों और बनते फलों दोनों पर नजर रखें।",
                "खेती के औजार नियमित रूप से साफ करें।",
            ],
        },
    },
    "Tomato__Tomato_mosaic_virus": {
        "crop_key": "tomato",
        "category": "viral",
        "is_healthy": False,
        "summary": {
            "en": "Tomato mosaic virus (ToMV) is a highly contagious plant virus causing mottled green-yellow leaves. It has no direct chemical cure.",
            "hi": "टोमेटो मोज़ेक वायरस (ToMV) एक संक्रामक विषाणु रोग है जिससे पत्तियों पर हल्के-गहरे हरे चितकबरे धब्बे बनते हैं। इसका कोई सीधा रासायनिक इलाज नहीं है।",
        },
        "symptoms": {
            "en": [
                "Mottled light and dark green 'mosaic' pattern on leaves.",
                "Narrow, twisted, or deformed new leaves.",
                "Stunted plant growth and reduced fruit yield or uneven ripening.",
            ],
            "hi": [
                "पत्तियों पर हल्के और गहरे हरे रंग का चितकबरा (मोज़ेक) पैटर्न।",
                "नई पत्तियों का सिकुड़ना, मुड़ना या आकार बिगड़ना।",
                "पौधे की बढ़वार रुक जाना और कम पैदावार।",
            ],
        },
        "causes": {
            "en": [
                "Spreads easily by physical contact: hands, pruning tools, clothing, and tobacco products.",
                "Can also be carried on contaminated seeds and plant debris.",
            ],
            "hi": [
                "यह छूने से बहुत तेजी से फैलता है: हाथों, औजारों, कपड़ों और तंबाकू उत्पादों से।",
                "संक्रमित बीज और पुराने अवशेषों से भी फैल सकता है।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Viruses cannot be cured once inside a plant; gently remove and safely dispose of confirmed infected plants.",
                "Wash hands thoroughly with soap and water and disinfect tools before touching healthy plants.",
                "Avoid handling healthy plants immediately after touching infected ones or tobacco.",
            ],
            "hi": [
                "वायरस का कोई दवा से इलाज नहीं होता; पक्के तौर पर संक्रमित पौधों को सावधानी से निकालकर नष्ट कर दें।",
                "स्वस्थ पौधों को छूने से पहले हाथ साबुन से धोएं और औजार साफ करें।",
                "तंबाकू छूने या धूम्रपान के बाद पौधों को न छुएं।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "No fungicide or pesticide can cure a viral infection.",
                "Focus entirely on strict hygiene, removing infected plants, and planting resistant varieties next season.",
            ],
            "hi": [
                "कोई भी फफूंदनाशक या कीटनाशक वायरस को ठीक नहीं कर सकता।",
                "पूरा ध्यान सफाई, संक्रमित पौधों को हटाने और अगले सीजन में प्रतिरोधी किस्में लगाने पर दें।",
            ],
        },
        "prevention": {
            "en": [
                "Choose ToMV-resistant tomato varieties.",
                "Buy certified clean seeds and inspect nursery seedlings carefully.",
                "Remove weeds around the field perimeter.",
            ],
            "hi": [
                "मोज़ेक-प्रतिरोधी टमाटर की किस्मों का चुनाव करें।",
                "प्रमाणित स्वस्थ बीज और पौध ही लें।",
                "खेत की मेड़ों से खरपतवार साफ रखें।",
            ],
        },
        "precautions": {
            "en": [
                "Work in healthy rows first and suspected rows last.",
                "Do not save seeds from symptomatic plants.",
            ],
            "hi": [
                "पहले स्वस्थ कतारों में काम करें और संदिग्ध पौधों को सबसे बाद में देखें।",
                "रोगग्रस्त पौधों से बीज न बचाएं।",
            ],
        },
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "crop_key": "tomato",
        "category": "viral",
        "is_healthy": False,
        "summary": {
            "en": "Tomato yellow leaf curl virus (TYLCV) is spread by whiteflies and causes severe upward curling, yellowing, and stunting.",
            "hi": "येलो लीफ कर्ल वायरस (पत्ता मरोड़) सफेद मक्खी (व्हाइटफ्लाई) द्वारा फैलता है और पत्तियां ऊपर की ओर मुड़कर पीली पड़ जाती हैं।",
        },
        "symptoms": {
            "en": [
                "Leaves curl sharply upward and inward like small cups.",
                "Distinct yellowing along leaf margins and between veins.",
                "Severe stunting, bushy appearance, and flower/fruit drop.",
            ],
            "hi": [
                "पत्तियां ऊपर और अंदर की ओर प्याली की तरह मुड़ जाती हैं।",
                "पत्तियों के किनारे और शिराओं के बीच पीलापन आ जाता है।",
                "पौधा बौना रह जाता है और फूल-फल कम लगते हैं।",
            ],
        },
        "causes": {
            "en": [
                "Virus transmitted primarily by the silverleaf whitefly (Bemisia tabaci).",
                "Not spread directly by touching leaves, but quickly moves via whiteflies between crops and weeds.",
            ],
            "hi": [
                "यह वायरस मुख्य रूप से सफेद मक्खी (व्हाइटफ्लाई) के काटने से फैलता है।",
                "आसपास के संक्रमित पौधों और खरपतवार से सफेद मक्खी इसे खेत में लाती है।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Install yellow sticky traps around the field to monitor and trap whiteflies.",
                "Remove and destroy severely curled young plants early to stop whiteflies from spreading the virus.",
                "Use insect-proof net protection in nurseries and ask experts about neem-oil vector management.",
            ],
            "hi": [
                "सफेद मक्खी पर नजर रखने और पकड़ने के लिए खेत में पीले चिपचिपे कार्ड (येलो स्टिकी ट्रैप) लगाएं।",
                "तेजी से फैले छोटे संक्रमित पौधों को शुरुआत में ही हटाकर नष्ट करें।",
                "नर्सरी में कीट-रोधी जाली (इंसेक्ट नेट) लगाएं और विशेषज्ञ से नीम-आधारित प्रबंधन पूछें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "There is no chemical cure for the virus itself — management targets the whitefly vector.",
                "Consult your local agricultural officer or KVK for safe, registered whitefly control guidelines.",
            ],
            "hi": [
                "वायरस के लिए कोई सीधी दवा नहीं है — केवल सफेद मक्खी को नियंत्रित किया जा सकता है।",
                "सफेद मक्खी के सुरक्षित और प्रमाणित नियंत्रण के लिए स्थानीय कृषि अधिकारी या KVK से संपर्क करें।",
            ],
        },
        "prevention": {
            "en": [
                "Plant TYLCV-tolerant/resistant tomato hybrids.",
                "Keep nursery seedlings covered with fine insect mesh (40–50 mesh).",
                "Clear alternate weed hosts around field borders before transplanting.",
            ],
            "hi": [
                "पत्ता मरोड़ सहनशील/प्रतिरोधी संकर किस्में लगाएं।",
                "नर्सरी में पौधों को बारीक कीट-रोधी जाली से ढककर रखें।",
                "रोपाई से पहले मेड़ों के आसपास के खरपतवार साफ करें।",
            ],
        },
        "precautions": {
            "en": [
                "Check the undersides of young leaves regularly for tiny whiteflies.",
                "Avoid planting new tomato crops directly beside old infected fields.",
            ],
            "hi": [
                "नई पत्तियों के नीचे सफेद मक्खी की नियमित जांच करें।",
                "पुरानी संक्रमित फसल के ठीक बगल में नई रोपाई से बचें।",
            ],
        },
    },
    "Potato___Early_blight": {
        "crop_key": "potato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Potato early blight (Alternaria solani) forms dark brown concentric-ring lesions on older foliage and can reduce tuber yield.",
            "hi": "आलू का अर्ली ब्लाइट (अगेती झुलसा) पुरानी पत्तियों पर छल्लेदार भूरे धब्बे बनाता है और अधिक होने पर पैदावार घटा सकता है।",
        },
        "symptoms": {
            "en": [
                "Dark brown lesions with concentric 'target' rings on older lower leaves.",
                "Yellowing around spots followed by leaf drying.",
                "Severe cases weaken canopy and reduce tuber sizing.",
            ],
            "hi": [
                "नीचे की पुरानी पत्तियों पर गहरे भूरे और छल्लेदार धब्बे।",
                "धब्बों के आसपास पीलापन और पत्तियों का सूखना।",
                "गंभीर स्थिति में पौधा कमजोर होकर कंद (आलू) का आकार छोटा रह जाता है।",
            ],
        },
        "causes": {
            "en": [
                "Fungus Alternaria solani surviving in soil and old potato/tomato residue.",
                "Warm days with alternating humidity/dew and plant nutrient stress.",
            ],
            "hi": [
                "अल्टरनेरिया सोलानाई फफूंद जो मिट्टी और पुराने फसल अवशेषों में रहती है।",
                "गर्म दिन और रात की ओस/नमी तथा पोषण की कमी।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Remove badly affected lower leaves to slow spread.",
                "Ensure balanced soil nutrition and steady watering to reduce plant stress.",
                "Ask local advisors about certified bio-fungicides (e.g., Trichoderma soil care).",
            ],
            "hi": [
                "बहुत प्रभावित निचली पत्तियों को हटाकर खेत साफ रखें।",
                "पौधों में पोषण और सिंचाई संतुलित रखें।",
                "स्थानीय विशेषज्ञ से जैव-फफूंदनाशक (जैसे ट्राइकोडर्मा) पर सलाह लें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Confirm the diagnosis with a local agricultural expert before spraying.",
                "Registered protectant fungicides (e.g., Mancozeb or Chlorothalonil class) are typically applied per label instructions when conditions favor disease.",
            ],
            "hi": [
                "छिड़काव से पहले स्थानीय कृषि विशेषज्ञ से पुष्टि करें।",
                "अनुकूल मौसम में विशेषज्ञ लेबल निर्देशों के अनुसार प्रमाणित सुरक्षात्मक फफूंदनाशक सुझाते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Use certified healthy seed tubers and practice a 3-year crop rotation.",
                "Avoid excessive leaf wetness by scheduling irrigation in the morning.",
                "Remove haulms/debris cleanly after harvest.",
            ],
            "hi": [
                "प्रमाणित स्वस्थ बीज आलू बोएं और 3 साल का फसल चक्र अपनाएं।",
                "पत्तियों को लंबे समय तक गीला न रखें; सिंचाई सुबह करें।",
                "खुदाई के बाद फसल के अवशेष साफ कर दें।",
            ],
        },
        "precautions": {
            "en": [
                "Monitor lower leaves weekly once plants reach flowering stage.",
                "Ensure balanced nitrogen and potassium fertilization.",
            ],
            "hi": [
                "फूल आने की अवस्था से नीचे की पत्तियों की साप्ताहिक जांच करें।",
                "नाइट्रोजन और पोटाश का संतुलित उपयोग करें।",
            ],
        },
    },
    "Potato___Late_blight": {
        "crop_key": "potato",
        "category": "fungal",
        "is_healthy": False,
        "summary": {
            "en": "Potato late blight (Phytophthora infestans) is a serious, rapidly spreading disease in cool, foggy, and wet conditions.",
            "hi": "आलू का लेट ब्लाइट (पछेती झुलसा) ठंडे, कोहरे और नमी वाले मौसम में बहुत तेजी से फैलने वाला गंभीर रोग है।",
        },
        "symptoms": {
            "en": [
                "Water-soaked dark green to black lesions spreading rapidly across leaves and stems.",
                "White downy growth on leaf undersides during cool humid mornings.",
                "Entire foliage can collapse quickly and produce an unpleasant odor in severe outbreaks.",
            ],
            "hi": [
                "पत्तियों और तनों पर पानी से भीगे गहरे हरे-काले धब्बे जो तेजी से बढ़ते हैं।",
                "कोहरे या नमी वाली सुबह में पत्ती के नीचे सफेद फफूंद जैसी परत।",
                "तेज प्रकोप में पूरी पत्तियां जल्दी काली पड़कर सूखने लगती हैं।",
            ],
        },
        "causes": {
            "en": [
                "Phytophthora infestans pathogen traveling quickly by wind and rain.",
                "Cool weather (12–20°C), high humidity (>80%), fog, or light rain.",
            ],
            "hi": [
                "फाइटोफ्थोरा इन्फेस्टन्स रोगाणु जो हवा और बारिश से तेजी से फैलता है।",
                "ठंडा मौसम (12–20°C), कोहरा और 80% से अधिक नमी।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Immediately remove and safely destroy infected plant patches to limit wind-borne spores.",
                "Avoid overhead irrigation and keep ridges well drained.",
                "Monitor weather forecasts closely; preventive copper-based sprays may be discussed with local advisors.",
            ],
            "hi": [
                "संक्रमित हिस्सों को तुरंत हटाकर नष्ट करें ताकि हवा से रोग न फैले।",
                "ऊपर से सिंचाई न करें और खेत में जल निकासी अच्छी रखें।",
                "कोहरे/बारिश के मौसम की निगरानी रखें और विशेषज्ञ से कॉपर-आधारित सुरक्षा पर सलाह लें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Seek urgent local KVK/agronomist confirmation because late blight spreads very fast.",
                "Advisors commonly recommend registered preventive or systemic late-blight fungicides with strict label dosing and safety gear.",
            ],
            "hi": [
                "लेट ब्लाइट बहुत तेजी से फैलता है, इसलिए तुरंत KVK या कृषि विशेषज्ञ से पुष्टि करें।",
                "विशेषज्ञ आमतौर पर सुरक्षात्मक या सिस्टमिक प्रमाणित फफूंदनाशक लेबल निर्देशों के अनुसार सुझाते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Plant only certified late-blight-free seed tubers.",
                "Ensure proper hilling/earthing up to protect tubers from spores.",
                "Choose tolerant potato varieties suitable for your region.",
            ],
            "hi": [
                "केवल प्रमाणित रोग-मुक्त बीज आलू ही बोएं।",
                "मेड़ पर सही मिट्टी चढ़ाएं ताकि कंद सुरक्षित रहें।",
                "अपने क्षेत्र के लिए उपयुक्त सहनशील किस्में चुनें।",
            ],
        },
        "precautions": {
            "en": [
                "Inspect the field every 2–3 days during foggy or overcast weather.",
                "Do not leave discarded tubers/cull piles near the field.",
            ],
            "hi": [
                "कोहरे या बादल वाले दिनों में हर 2–3 दिन में खेत की जांच करें।",
                "खराब आलू के ढेर खेत के पास न छोड़ें।",
            ],
        },
    },
    "Pepper__bell___Bacterial_spot": {
        "crop_key": "bell_pepper",
        "category": "bacterial",
        "is_healthy": False,
        "summary": {
            "en": "Bacterial spot in bell pepper causes small dark lesions on leaves and fruits, often leading to leaf drop in warm wet weather.",
            "hi": "शिमला मिर्च में बैक्टीरियल स्पॉट (जीवाणु धब्बा) पत्तियों और फलों पर छोटे काले धब्बे बनाता है और गर्म-नम मौसम में पत्तियां गिरा देता है।",
        },
        "symptoms": {
            "en": [
                "Water-soaked dark spots on leaves that turn brown or black with yellow borders.",
                "Severely spotted leaves turn yellow and drop prematurely.",
                "Raised scabby spots can appear on bell pepper fruits.",
            ],
            "hi": [
                "पत्तियों पर पानी जैसे गहरे धब्बे जो बाद में पीले किनारे के साथ काले पड़ जाते हैं।",
                "अधिक प्रभावित पत्तियां पीली होकर समय से पहले गिर जाती हैं।",
                "शिमला मिर्च के फलों पर भी खुरदुरे दाग दिख सकते हैं।",
            ],
        },
        "causes": {
            "en": [
                "Xanthomonas bacteria spread through rain splash, infected seeds, and wet tools.",
                "Warm, humid conditions accelerate bacterial multiplication.",
            ],
            "hi": [
                "ज़ैंथोमोनास जीवाणु बारिश के छींटों, संक्रमित बीज और गीले औजारों से फैलता है।",
                "गर्म और नम वातावरण में यह रोग तेजी से बढ़ता है।",
            ],
        },
        "organic_treatments": {
            "en": [
                "Do not work with plants while foliage is wet.",
                "Remove badly infected leaves and maintain good row spacing.",
                "Consult local experts about approved copper-based protective options.",
            ],
            "hi": [
                "गीले पौधों को छूने या छंटाई से बचें।",
                "अधिक प्रभावित पत्तियों को हटाएं और हवा का संचार अच्छा रखें।",
                "विशेषज्ञ से प्रमाणित कॉपर-आधारित जैविक उपाय के बारे में सलाह लें।",
            ],
        },
        "chemical_treatments": {
            "en": [
                "Sanitation and prevention are primary because bacteria are difficult to cure chemically.",
                "Local agricultural officers may advise registered copper bactericides strictly per label.",
            ],
            "hi": [
                "जीवाणु रोग का केवल दवा से इलाज कठिन है, इसलिए सफाई और रोकथाम जरूरी है।",
                "स्थानीय कृषि अधिकारी लेबल के अनुसार प्रमाणित कॉपर जीवाणुनाशक सुझा सकते हैं।",
            ],
        },
        "prevention": {
            "en": [
                "Use certified clean seeds and disease-free nursery seedlings.",
                "Avoid overhead sprinklers; use drip irrigation.",
                "Rotate away from peppers and tomatoes for 2–3 years.",
            ],
            "hi": [
                "प्रमाणित रोग-मुक्त बीज और स्वस्थ नर्सरी पौध उपयोग करें।",
                "फव्वारा सिंचाई से बचें; ड्रिप सिंचाई अपनाएं।",
                "मिर्च और टमाटर के बाद 2–3 साल अन्य फसल बोएं।",
            ],
        },
        "precautions": {
            "en": [
                "Sanitize pruning tools between plants.",
                "Monitor new shoots closely after heavy rains.",
            ],
            "hi": [
                "पौधों के बीच औजारों की सफाई करते रहें।",
                "तेज बारिश के बाद नई बढ़वार की जांच करें।",
            ],
        },
    },
    "Tomato_healthy": {
        "crop_key": "tomato",
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": "The uploaded tomato leaf shows no strong visual signs of the diseases supported by our model.",
            "hi": "अपलोड की गई टमाटर की पत्ती में हमारे मॉडल द्वारा समर्थित बीमारियों के कोई स्पष्ट लक्षण नहीं दिखे।",
        },
        "symptoms": {
            "en": ["Even green leaf color without prominent dark spots or severe curling."],
            "hi": ["पत्ती का हरा रंग एक समान है और गहरे धब्बे या गंभीर मरोड़ के संकेत नहीं दिख रहे।"],
        },
        "causes": {"en": ["Good crop health and care practices."], "hi": ["अच्छी देखभाल और अनुकूल फसल स्वास्थ्य।"]},
        "organic_treatments": {"en": ["No treatment is currently needed. Continue routine organic care and composting."], "hi": ["अभी किसी उपचार की जरूरत नहीं है। सामान्य जैविक देखभाल जारी रखें।"]},
        "chemical_treatments": {"en": ["Do not apply unnecessary pesticides or fungicides on healthy crops."], "hi": ["स्वस्थ फसल पर अनावश्यक कीटनाशक या फफूंदनाशक का छिड़काव न करें।"]},
        "prevention": {
            "en": ["Keep watering at the base in the morning.", "Maintain spacing and weed-free borders.", "Inspect leaves weekly for early signs."],
            "hi": ["सुबह जड़ में सिंचाई करें।", "पौधों के बीच सही दूरी और खेत की सफाई रखें।", "हर हफ्ते पत्तियों की सामान्य जांच करते रहें।"],
        },
        "precautions": {
            "en": ["Continue checking the underside of leaves and weather humidity alerts."],
            "hi": ["पत्तियों की निचली सतह और मौसम की नमी पर नजर रखें।"],
        },
    },
    "Potato___healthy": {
        "crop_key": "potato",
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": "The uploaded potato leaf shows no strong visual signs of Early or Late Blight.",
            "hi": "अपलोड की गई आलू की पत्ती में अगेती या पछेती झुलसा रोग के कोई स्पष्ट लक्षण नहीं दिखे।",
        },
        "symptoms": {
            "en": ["Healthy green foliage without water-soaked or concentric brown lesions."],
            "hi": ["पत्ती स्वस्थ हरी है और भूरे या काले धब्बे नहीं दिख रहे।"],
        },
        "causes": {"en": ["Healthy plant management."], "hi": ["अच्छा फसल प्रबंधन।"]},
        "organic_treatments": {"en": ["No treatment needed right now."], "hi": ["अभी किसी उपचार की आवश्यकता नहीं है।"]},
        "chemical_treatments": {"en": ["Avoid unnecessary chemical sprays on healthy potato crops."], "hi": ["स्वस्थ आलू की फसल पर अनावश्यक रसायनों का उपयोग न करें।"]},
        "prevention": {
            "en": ["Maintain proper earthing up/hilling.", "Monitor closely during cool foggy weather.", "Keep good drainage in rows."],
            "hi": ["समय पर मिट्टी चढ़ाते रहें।", "कोहरे और ठंडे मौसम में विशेष निगरानी रखें।", "खेत में जल निकासी अच्छी रखें।"],
        },
        "precautions": {
            "en": ["Re-scan immediately if dark spots appear after fog or rain."],
            "hi": ["कोहरे या बारिश के बाद धब्बे दिखते ही दोबारा जांच करें।"],
        },
    },
    "Pepper__bell___healthy": {
        "crop_key": "bell_pepper",
        "category": "healthy",
        "is_healthy": True,
        "summary": {
            "en": "The uploaded bell pepper leaf shows no strong visual signs of bacterial spot.",
            "hi": "अपलोड की गई शिमला मिर्च की पत्ती में बैक्टीरियल स्पॉट के कोई स्पष्ट लक्षण नहीं दिखे।",
        },
        "symptoms": {
            "en": ["Smooth, healthy green leaf surface without dark lesions."],
            "hi": ["पत्ती चिकनी और स्वस्थ हरी है, काले धब्बे नहीं दिख रहे।"],
        },
        "causes": {"en": ["Good growing conditions."], "hi": ["अच्छी देखभाल और अनुकूल वातावरण।"]},
        "organic_treatments": {"en": ["No treatment needed. Continue balanced watering and nutrition."], "hi": ["अभी किसी उपचार की जरूरत नहीं है। संतुलित सिंचाई और पोषण जारी रखें।"]},
        "chemical_treatments": {"en": ["Avoid unnecessary pesticide sprays on healthy plants."], "hi": ["स्वस्थ पौधों पर अनावश्यक दवा न छिड़कें।"]},
        "prevention": {
            "en": ["Water near roots in the morning.", "Inspect leaves weekly for pests or spots.", "Keep tools and field borders clean."],
            "hi": ["सुबह जड़ के पास पानी दें।", "हर हफ्ते कीट और धब्बों की जांच करें।", "औजार और मेड़ें साफ रखें।"],
        },
        "precautions": {
            "en": ["Stay alert during rainy or humid spells."],
            "hi": ["बरसात और नमी के दिनों में सतर्क रहें।"],
        },
    },
}

# Merge the 15 newly trained v2.0 EfficientNetV2-S classes (10 additional crops)
from .disease_kb_v2 import V2_CROP_NAMES, V2_DISEASE_NAMES, V2_DISEASE_PROFILES

CROP_NAMES.update(V2_CROP_NAMES)
DISEASE_NAMES.update(V2_DISEASE_NAMES)
DISEASE_PROFILES.update(V2_DISEASE_PROFILES)

# Merge the 20 newly trained Wave 2 v3.0 classes (Rice, Banana, Mango, Citrus, Guava, Papaya, Apple Black Rot)
from .disease_kb_v3 import V3_CROP_NAMES, V3_DISEASE_NAMES, V3_DISEASE_PROFILES

CROP_NAMES.update(V3_CROP_NAMES)
DISEASE_NAMES.update(V3_DISEASE_NAMES)
DISEASE_PROFILES.update(V3_DISEASE_PROFILES)

# Merge Wave 6A field-crop profiles (Wheat, Sugarcane, Cotton, Groundnut — CC BY 4.0)
from .disease_kb_wave6a import WAVE6A_CROP_NAMES, WAVE6A_DISEASE_NAMES, WAVE6A_DISEASE_PROFILES

CROP_NAMES.update(WAVE6A_CROP_NAMES)
DISEASE_NAMES.update(WAVE6A_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6A_DISEASE_PROFILES)

# Merge Wave 6B vegetable-crop profiles (11 Indian vegetables, 40 classes — VegHealth14 CC BY 4.0)
from .disease_kb_wave6b import WAVE6B_CROP_NAMES, WAVE6B_DISEASE_NAMES, WAVE6B_DISEASE_PROFILES

CROP_NAMES.update(WAVE6B_CROP_NAMES)
DISEASE_NAMES.update(WAVE6B_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6B_DISEASE_PROFILES)

# Merge Wave 6C commercial/oilseed/pulse/plantation profiles (Jute, Sunflower, Black Gram, Tea, Coconut)
from .disease_kb_wave6c import WAVE6C_CROP_NAMES, WAVE6C_DISEASE_NAMES, WAVE6C_DISEASE_PROFILES

CROP_NAMES.update(WAVE6C_CROP_NAMES)
DISEASE_NAMES.update(WAVE6C_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6C_DISEASE_PROFILES)

# Merge Wave 6D profiles (Turmeric, Pineapple, Onion, Watermelon — CC BY 4.0)
from .disease_kb_wave6d import WAVE6D_CROP_NAMES, WAVE6D_DISEASE_NAMES, WAVE6D_DISEASE_PROFILES

CROP_NAMES.update(WAVE6D_CROP_NAMES)
DISEASE_NAMES.update(WAVE6D_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6D_DISEASE_PROFILES)

# Merge Wave 6E profiles (Spinach, Mustard, Coffee — CC BY 4.0)
from .disease_kb_wave6e import WAVE6E_CROP_NAMES, WAVE6E_DISEASE_NAMES, WAVE6E_DISEASE_PROFILES

CROP_NAMES.update(WAVE6E_CROP_NAMES)
DISEASE_NAMES.update(WAVE6E_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6E_DISEASE_PROFILES)

# Merge Wave 6F profiles (Sesame, Sorghum — CC BY 4.0)
from .disease_kb_wave6f import WAVE6F_CROP_NAMES, WAVE6F_DISEASE_NAMES, WAVE6F_DISEASE_PROFILES

CROP_NAMES.update(WAVE6F_CROP_NAMES)
DISEASE_NAMES.update(WAVE6F_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6F_DISEASE_PROFILES)

# Merge Wave 6G profiles (Pigeon Pea, Green Gram, Broccoli, Aloe Vera — CC BY 4.0)
from .disease_kb_wave6g import WAVE6G_CROP_NAMES, WAVE6G_DISEASE_NAMES, WAVE6G_DISEASE_PROFILES

CROP_NAMES.update(WAVE6G_CROP_NAMES)
DISEASE_NAMES.update(WAVE6G_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6G_DISEASE_PROFILES)

# Merge Wave 6H profiles (Peas / Matar, Litchi — CC BY 4.0)
from .disease_kb_wave6h import WAVE6H_CROP_NAMES, WAVE6H_DISEASE_NAMES, WAVE6H_DISEASE_PROFILES

CROP_NAMES.update(WAVE6H_CROP_NAMES)
DISEASE_NAMES.update(WAVE6H_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6H_DISEASE_PROFILES)

# Merge Wave 6I profiles (Garlic, Rubber — CC BY 4.0)
from .disease_kb_wave6i import WAVE6I_CROP_NAMES, WAVE6I_DISEASE_NAMES, WAVE6I_DISEASE_PROFILES

CROP_NAMES.update(WAVE6I_CROP_NAMES)
DISEASE_NAMES.update(WAVE6I_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6I_DISEASE_PROFILES)

# Merge Wave 6J profiles (Garlic, Tulsi, Barley — CC BY 4.0)
from .disease_kb_wave6j import WAVE6J_CROP_NAMES, WAVE6J_DISEASE_NAMES, WAVE6J_DISEASE_PROFILES

CROP_NAMES.update(WAVE6J_CROP_NAMES)
DISEASE_NAMES.update(WAVE6J_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6J_DISEASE_PROFILES)

# Merge Wave 6K profiles (Pearl Millet/Bajra, Black Pepper, Pear — CC BY 4.0)
from .disease_kb_wave6k import WAVE6K_CROP_NAMES, WAVE6K_DISEASE_NAMES, WAVE6K_DISEASE_PROFILES

CROP_NAMES.update(WAVE6K_CROP_NAMES)
DISEASE_NAMES.update(WAVE6K_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6K_DISEASE_PROFILES)

# Merge Wave 6L profiles (Lentil/Masoor, Lettuce, Pomegranate — CC BY 4.0 / Apache-2.0)
from .disease_kb_wave6l import WAVE6L_CROP_NAMES, WAVE6L_DISEASE_NAMES, WAVE6L_DISEASE_PROFILES

CROP_NAMES.update(WAVE6L_CROP_NAMES)
DISEASE_NAMES.update(WAVE6L_DISEASE_NAMES)
DISEASE_PROFILES.update(WAVE6L_DISEASE_PROFILES)


def get_crop_name(crop_key: str | None, lang: str) -> str:
    if not crop_key:
        return "Crop"
    entry = CROP_NAMES.get(crop_key, {})
    return entry.get(lang) or entry.get("en") or crop_key


def get_disease_name(prediction_key: str | None, lang: str) -> str:
    if not prediction_key:
        return "Unknown"
    entry = DISEASE_NAMES.get(prediction_key, {})
    return entry.get(lang) or entry.get("en") or prediction_key.replace("_", " ")


def get_category_label(category: str | None, lang: str) -> str:
    if not category:
        return ""
    entry = CATEGORY_LABELS.get(category, {})
    return entry.get(lang) or entry.get("en") or category


def get_disclaimer(lang: str) -> str:
    return DISCLAIMERS.get(lang) or DISCLAIMERS["en"]


def _pick_lang(mapping: dict[str, Any], lang: str) -> Any:
    if lang in mapping:
        return mapping[lang]
    # Regional Indic fallback: Bhojpuri/Marathi closely share Devanagari readability with Hindi
    if lang in {"bho"} and "hi" in mapping:
        return mapping["hi"]
    return mapping.get("en") if lang == "en" else mapping.get("hi", mapping.get("en"))


def build_base_report(prediction_key: str, lang: str) -> dict[str, Any]:
    profile = DISEASE_PROFILES.get(prediction_key)
    if not profile:
        return {
            "crop_key": None,
            "crop_name": "Unknown Crop",
            "disease_name": prediction_key.replace("_", " "),
            "category": "unknown",
            "category_label": "Unknown",
            "is_healthy": False,
            "summary": "",
            "symptoms": [],
            "causes": [],
            "organic_treatments": [],
            "chemical_treatments": [],
            "prevention": [],
            "precautions": [],
            "disclaimer": get_disclaimer(lang),
        }

    crop_key = profile["crop_key"]
    category = profile["category"]
    extra = EXTRA_CARE_GUIDANCE.get(prediction_key, DEFAULT_HEALTHY_CARE)
    return {
        "crop_key": crop_key,
        "crop_name": get_crop_name(crop_key, lang),
        "disease_name": get_disease_name(prediction_key, lang),
        "disease_name_en": get_disease_name(prediction_key, "en"),
        "disease_name_hi": get_disease_name(prediction_key, "hi"),
        "category": category,
        "category_label": get_category_label(category, lang),
        "is_healthy": profile["is_healthy"],
        "summary": _pick_lang(profile["summary"], lang),
        "symptoms": _pick_lang(profile["symptoms"], lang),
        "causes": _pick_lang(profile["causes"], lang),
        "organic_treatments": _pick_lang(profile["organic_treatments"], lang),
        "chemical_treatments": _pick_lang(profile["chemical_treatments"], lang),
        "active_ingredients": extra.get("active_ingredients", []),
        "prevention": _pick_lang(profile["prevention"], lang),
        "irrigation": _pick_lang(extra["irrigation"], lang),
        "follow_up": _pick_lang(extra["follow_up"], lang),
        "precautions": _pick_lang(profile["precautions"], lang),
        "disclaimer": get_disclaimer(lang),
        "translation_source": "native" if lang in {"en", "hi"} else "localized_core",
    }
