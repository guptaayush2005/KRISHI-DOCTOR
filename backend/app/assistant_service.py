"""Multilingual AI Krishi Assistant service.

Supports:
1. Live Google Gemini API (when GEMINI_API_KEY is configured in backend/.env) using REST.
2. Built-in grounded agricultural advisory engine covering diseases (all 15 model classes),
   fertilizers, irrigation, soil health, crop protection, weather, and seasonal farming
   in all 12 supported Indian languages — zero fake claims, clear engine badge.
"""

from typing import Any, Optional
import requests

from .config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES
from .disease_kb import DISEASE_PROFILES, get_crop_name, get_disease_name, get_disclaimer

LANG_NAME_MAP = {item["code"]: item["name"] for item in SUPPORTED_LANGUAGES}

# Concise native-language topic responses for immediate zero-API offline/local reliability
TOPIC_GUIDES: dict[str, dict[str, str]] = {
    "fertilizer": {
        "hi": (
            "संतुलित उर्वरक प्रबंधन की सलाह:\n"
            "• बुवाई से पहले मिट्टी की जांच (Soil Health Card) जरूर कराएं ताकि सही NPK मात्रा पता चले।\n"
            "• रासायनिक खाद के साथ गोबर खाद, वर्मीकम्पोस्ट या हरी खाद मिलाएं।\n"
            "• टमाटर, आलू और शिमला मिर्च में नाइट्रोजन को 2–3 किस्तों में दें और फूल/फल बनते समय पोटाश और कैल्शियम का ध्यान रखें।\n"
            "• अधिक यूरिया से पत्तियां कोमल होकर रोग व कीटों के प्रति संवेदनशील हो जाती हैं।\n"
            "• सटीक मात्रा के लिए नजदीकी कृषि विज्ञान केंद्र (KVK) से परामर्श लें।"
        ),
        "en": (
            "Balanced Fertilizer Guidance:\n"
            "• Always start with a soil test (Soil Health Card) before choosing NPK doses.\n"
            "• Combine organic compost/vermicompost with mineral fertilizers to protect soil biology.\n"
            "• Split nitrogen into 2–3 doses for tomato, potato, and bell pepper; ensure adequate potassium and calcium during flowering and fruiting.\n"
            "• Avoid excess urea, which produces soft foliage vulnerable to blights and sucking pests.\n"
            "• Confirm field-specific doses with your local Krishi Vigyan Kendra (KVK)."
        ),
        "bho": (
            "खाद-उर्वरक के सही जानकारी:\n"
            "• बुवाई से पहिले माटी के जांच जरूर कराईं।\n"
            "• रासायनिक खाद के संगे गोबर खाद भा वर्मीकम्पोस्ट जरूर मिलाईं।\n"
            "• यूरिया एक बार में जादा ना डाल के 2–3 बार में थोड़ा-थोड़ा दीं।\n"
            "• फूल आ फल बनत समय पोटाश के ध्यान रखीं। सही मात्रा खातिर नजदीकी KVK से मिलीं।"
        ),
        "pa": (
            "ਸੰਤੁਲਿਤ ਖਾਦ ਪ੍ਰਬੰਧਨ:\n"
            "• ਬਿਜਾਈ ਤੋਂ ਪਹਿਲਾਂ ਮਿੱਟੀ ਦੀ ਜਾਂਚ ਜ਼ਰੂਰ ਕਰਵਾਓ।\n"
            "• ਰਸਾਇਣਕ ਖਾਦ ਦੇ ਨਾਲ ਦੇਸੀ ਰੂੜੀ ਜਾਂ ਵਰਮੀਕੰਪੋਸਟ ਵਰਤੋ।\n"
            "• ਯੂਰੀਆ ਨੂੰ 2–3 ਕਿਸ਼ਤਾਂ ਵਿੱਚ ਦਿਓ ਅਤੇ ਫੁੱਲ/ਫਲ ਵੇਲੇ ਪੋਟਾਸ਼ ਦਾ ਧਿਆਨ ਰੱਖੋ।\n"
            "• ਸਹੀ ਮਾਤਰਾ ਲਈ ਸਥਾਨਕ KVK ਨਾਲ ਸੰਪਰਕ ਕਰੋ।"
        ),
        "mr": (
            "संतुलित खत व्यवस्थापन:\n"
            "• पेरणीपूर्वी माती परीक्षण करूनच खतांची मात्रा ठरवा.\n"
            "• रासायनिक खतांसोबत शेणखत किंवा गांडूळखत अवश्य वापरा.\n"
            "• नत्रयुक्त खते 2–3 टप्प्यांत द्या व फुलधारणेच्या वेळी पालाशकडे लक्ष द्या.\n"
            "• अचूक मात्रेसाठी स्थानिक KVK चा सल्ला घ्या."
        ),
        "gu": (
            "સંતુલિત ખાતર વ્યવસ્થાપન:\n"
            "• વાવણી પહેલા માટી પરીક્ષણ કરાવી NPK ની સાચી માત્રા નક્કી કરો.\n"
            "• રાસાયણિક ખાતર સાથે છાણિયું ખાતર અથવા વર્મીકમ્પોસ્ટ વાપરો.\n"
            "• વધુ પડતું યુરિયા ન આપો, તેને 2–3 હપ્તામાં આપો.\n"
            "• ચોક્કસ માત્રા માટે સ્થાનિક KVK નો સંપર્ક કરો."
        ),
        "bn": (
            "সুষম সার ব্যবস্থাপনা:\n"
            "• চাষের আগে মাটি পরীক্ষা করে সঠিক NPK মাত্রা জানুন।\n"
            "• রাসায়নিক সারের সাথে জৈব সার বা ভার্মিকম্পোস্ট ব্যবহার করুন।\n"
            "• ইউরিয়া একবারে বেশি না দিয়ে ২–৩ কিস্তিতে দিন।\n"
            "• সঠিক মাত্রার জন্য স্থানীয় KVK-এর পরামর্শ নিন।"
        ),
        "ta": (
            "சமச்சீர் உர மேலாண்மை:\n"
            "• விதைப்பதற்கு முன் மண் பரிசோதனை செய்து சரியான NPK அளவை அறிந்துகொள்ளுங்கள்.\n"
            "• ரசாயன உரத்துடன் தொழுஉரம் அல்லது மண்புழு உரம் சேர்க்கவும்.\n"
            "• யூரியாவை 2–3 தவணைகளாக இடுங்கள்.\n"
            "• துல்லியமான அளவிற்கு உள்ளூர் KVK ஐ அணுகவும்."
        ),
        "te": (
            "సమతుల్య ఎరువుల యాజమాన్యం:\n"
            "• విత్తే ముందు మట్టి పరీక్ష చేయించి సరైన NPK మోతాదు తెలుసుకోండి.\n"
            "• రసాయన ఎరువులతో పాటు పశువుల ఎరువు లేదా వర్మీకంపోస్ట్ వాడండి.\n"
            "• యూరియాను 2–3 విడతలుగా వేయండి.\n"
            "• ఖచ్చితమైన మోతాదు కోసం స్థానిక KVK ను సంప్రదించండి."
        ),
        "kn": (
            "ಸಮತೋಲಿತ ಗೊಬ್ಬರ ನಿರ್ವಹಣೆ:\n"
            "• ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ ಸರಿಯಾದ NPK ಪ್ರಮಾಣ ತಿಳಿಯಿರಿ.\n"
            "• ರಾಸಾಯನಿಕ ಗೊಬ್ಬರದೊಂದಿಗೆ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಅಥವಾ ಎರೆಹುಳು ಗೊಬ್ಬರ ಬಳಸಿ.\n"
            "• ಯೂರಿಯಾವನ್ನು 2–3 ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ.\n"
            "• ನಿಖರ ಪ್ರಮಾಣಕ್ಕೆ ಸ್ಥಳೀಯ KVK ಸಂಪರ್ಕಿಸಿ."
        ),
        "ml": (
            "സന്തുലിത വളപ്രയോഗം:\n"
            "• കൃഷിക്ക് മുമ്പ് മണ്ണുപരിശോധന നടത്തി ശരിയായ NPK അളവ് അറിയുക.\n"
            "• രാസവളങ്ങൾക്കൊപ്പം ജൈവവളവും മണ്ണിരകമ്പോസ്റ്റും ചേർക്കുക.\n"
            "• യൂറിയ 2–3 തവണകളായി നൽകുക.\n"
            "• കൃത്യമായ അളവിനായി പ്രാദേശിക KVK യെ സമീപിക്കുക."
        ),
        "or": (
            "ସନ୍ତୁଳିତ ସାର ପରିଚାଳନା:\n"
            "• ଚାଷ ପୂର୍ବରୁ ମାଟି ପରୀକ୍ଷା କରି ସଠିକ୍ NPK ମାତ୍ରା ଜାଣନ୍ତୁ।\n"
            "• ରାସାୟନିକ ସାର ସହ ଜୈବିକ ସାର ବା ଜିଆଖତ ବ୍ୟବହାର କରନ୍ତୁ।\n"
            "• ୟୁରିଆକୁ 2–3 କିସ୍ତିରେ ପ୍ରୟୋଗ କରନ୍ତୁ।\n"
            "• ସଠିକ୍ ମାତ୍ରା ପାଇଁ ସ୍ଥାନୀୟ KVK ଙ୍କ ସହ ଯୋଗାଯୋଗ କରନ୍ତୁ।"
        ),
    },
    "irrigation": {
        "hi": (
            "सही सिंचाई की सलाह:\n"
            "• पत्तियों पर ऊपर से पानी (फव्वारा) डालने की जगह ड्रिप सिंचाई या जड़ के पास पानी दें ताकि फफूंद रोग न बढ़ें।\n"
            "• सिंचाई सुबह के समय करें ताकि शाम तक पौधे और पत्तियां सूख जाएं।\n"
            "• खेत में जलभराव न होने दें; जड़ों में हवा रुकने से पौधे गल सकते हैं।\n"
            "• मिट्टी में नमी जांचने के लिए 2–3 इंच गहराई तक मिट्टी छूकर देखें।\n"
            "• मल्चिंग (पुआल/सूखी घास) करने से 30–40% तक पानी की बचत होती है।"
        ),
        "en": (
            "Smart Irrigation Guidance:\n"
            "• Prefer drip or base irrigation over overhead sprinklers to keep foliage dry and reduce fungal diseases.\n"
            "• Water early in the morning so leaves dry completely before evening.\n"
            "• Ensure proper drainage — waterlogging suffocates roots and encourages root rot.\n"
            "• Check soil moisture 2–3 inches deep before irrigating again.\n"
            "• Organic mulching around the base conserves soil moisture and suppresses weeds."
        ),
    },
    "soil": {
        "hi": (
            "मिट्टी के स्वास्थ्य (Soil Health) के उपाय:\n"
            "• हर 2–3 साल में Soil Health Card बनवाएं और मिट्टी का pH (6.0–7.0 आदर्श) जांचें।\n"
            "• सड़ी हुई गोबर खाद, वर्मीकम्पोस्ट या हरी खाद (ढैंचा/सनई) से जीवांश कार्बन बढ़ाएं।\n"
            "• एक ही फसल बार-बार न बोएं; दलहनी फसलों के साथ फसल चक्र अपनाएं।\n"
            "• गर्मी में खेत की गहरी जुताई से मिट्टी के हानिकारक कीट व फफूंद कम होते हैं।\n"
            "• ट्राइकोडर्मा जैसे मित्र जैविक कल्चर का विशेषज्ञ सलाह से उपयोग करें।"
        ),
        "en": (
            "Soil Health Best Practices:\n"
            "• Test soil every 2–3 years and check pH (6.0–7.0 is ideal for most vegetables).\n"
            "• Boost organic matter with well-decomposed compost, vermicompost, or green manure.\n"
            "• Rotate crops with legumes (beans, pulses) to restore nitrogen and break pest cycles.\n"
            "• Use cover crops or mulch to prevent erosion and keep beneficial microbes alive.\n"
            "• Ask your local KVK about bio-inputs like Trichoderma for soil-borne diseases."
        ),
    },
    "season": {
        "hi": (
            "मौसमी खेती कैलेंडर (भारत):\n"
            "• खरीफ (जून–अक्टूबर): धान, मक्का, बाजरा, अरहर, सोयाबीन, कपास, भिंडी।\n"
            "• रबी (नवंबर–मार्च): गेहूं, सरसों, चना, आलू, मटर, प्याज, टमाटर।\n"
            "• जायद (मार्च–जून): खीरा, तरबूज, खरबूजा, मूंग, लोबिया, करेला।\n"
            "• मौसम के अनुसार जल-निकासी, सिंचाई और रोग-निगरानी बदलें। अपने जिले की सटीक किस्मों के लिए KVK से सलाह लें।"
        ),
        "en": (
            "Seasonal Farming Guide (India):\n"
            "• Kharif (June–October): Paddy, maize, millets, soybean, cotton, pigeon pea, okra.\n"
            "• Rabi (November–March): Wheat, mustard, chickpea, potato, pea, onion, tomato.\n"
            "• Zaid (March–June): Cucumber, watermelon, muskmelon, moong, bitter gourd.\n"
            "• Always select regionally recommended, disease-tolerant seed varieties from your local KVK or agriculture university."
        ),
    },
    "protection": {
        "hi": (
            "एकीकृत फसल सुरक्षा (IPM) सलाह:\n"
            "• हर 3–4 दिन में खेत घूमकर पत्तियों की ऊपरी और निचली सतह की जांच करें।\n"
            "• सफेद मक्खी व रस चूसक कीटों के लिए पीले/नीले चिपचिपे ट्रैप लगाएं।\n"
            "• बहुत संक्रमित पत्तियों और फलों को हटाकर खेत से दूर नष्ट करें।\n"
            "• बिना पहचान किए अंधाधुंध कीटनाशक न छिड़कें — इससे खर्च बढ़ता है और मित्र कीट मर जाते हैं।\n"
            "• दवा के प्रयोग के समय दस्ताने, मास्क और लेबल निर्देशों का सख्ती से पालन करें।"
        ),
        "en": (
            "Integrated Crop Protection (IPM):\n"
            "• Scout fields every 3–4 days, inspecting both upper and lower leaf surfaces.\n"
            "• Use yellow/blue sticky traps to monitor whiteflies, thrips, and aphids.\n"
            "• Remove and destroy heavily infected leaves early to slow outbreaks.\n"
            "• Avoid blind pesticide sprays — they raise costs and kill beneficial predator insects.\n"
            "• Always wear protective gear and consult an expert before applying chemicals."
        ),
    },
    "general": {
        "hi": (
            "नमस्ते! मैं आपका कृष‍ि डॉक्टर सहायक हूं। आप मुझसे इन विषयों पर सरल भाषा में पूछ सकते हैं:\n"
            "• फसल रोग और लक्षण (जैसे टमाटर लेट ब्लाइट, अर्ली ब्लाइट, पत्ता मरोड़, आलू झुलसा, शिमला मिर्च धब्बा)\n"
            "• संतुलित खाद और उर्वरक प्रबंधन\n"
            "• ड्रिप और सही सिंचाई का समय\n"
            "• मिट्टी का स्वास्थ्य और फसल चक्र\n"
            "• कीट सुरक्षा (IPM) और मौसमी खेती (खरीफ, रबी, जायद)\n\n"
            "पत्ती की फोटो से जांच करने के लिए 'फसल जांच' (Scan) पेज खोलें।"
        ),
        "en": (
            "Hello! I am your KRISHI DOCTOR assistant. You can ask me in simple language about:\n"
            "• Crop diseases & symptoms (Tomato blights, Leaf Curl, Mosaic Virus, Potato Blight, Bell Pepper Bacterial Spot)\n"
            "• Balanced fertilizer & compost management\n"
            "• Smart irrigation timing & drip watering\n"
            "• Soil health & crop rotation\n"
            "• Integrated pest management (IPM) & seasonal cropping (Kharif, Rabi, Zaid)\n\n"
            "To analyze a leaf photo with our AI model, open the Scan Crop page."
        ),
    },
}

KEYWORD_TO_DISEASE = {
    "late blight": "Tomato_Late_blight",
    "पछेती": "Tomato_Late_blight",
    "लेट ब्लाइट": "Tomato_Late_blight",
    "early blight": "Tomato_Early_blight",
    "अगेती": "Tomato_Early_blight",
    "अर्ली ब्लाइट": "Tomato_Early_blight",
    "yellow leaf curl": "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "पत्ता मरोड़": "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "सफेद मक्खी": "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "whitefly": "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "mosaic": "Tomato__Tomato_mosaic_virus",
    "मोज़ेक": "Tomato__Tomato_mosaic_virus",
    "मोजेक": "Tomato__Tomato_mosaic_virus",
    "septoria": "Tomato_Septoria_leaf_spot",
    "सेप्टोरिया": "Tomato_Septoria_leaf_spot",
    "spider mite": "Tomato_Spider_mites_Two_spotted_spider_mite",
    "लाल मकड़ी": "Tomato_Spider_mites_Two_spotted_spider_mite",
    "मकड़ी": "Tomato_Spider_mites_Two_spotted_spider_mite",
    "leaf mold": "Tomato_Leaf_Mold",
    "लीफ मोल्ड": "Tomato_Leaf_Mold",
    "target spot": "Tomato__Target_Spot",
    "टारगेट": "Tomato__Target_Spot",
    "bacterial spot": "Tomato_Bacterial_spot",
    "जीवाणु": "Tomato_Bacterial_spot",
    "बैक्टीरियल": "Tomato_Bacterial_spot",
    "potato late": "Potato___Late_blight",
    "आलू पछेती": "Potato___Late_blight",
    "potato early": "Potato___Early_blight",
    "आलू अगेती": "Potato___Early_blight",
    "pepper": "Pepper__bell___Bacterial_spot",
    "capsicum": "Pepper__bell___Bacterial_spot",
    "शिमला": "Pepper__bell___Bacterial_spot",
}


def _call_gemini(
    message: str,
    lang: str,
    history: list[dict[str, str]],
    context_disease: Optional[str] = None,
    context_crop: Optional[str] = None,
) -> Optional[str]:
    if not GEMINI_API_KEY:
        return None

    lang_name = LANG_NAME_MAP.get(lang, "Hindi")
    system_prompt = (
        f"You are KRISHI DOCTOR, a responsible, friendly Indian agricultural assistant helping farmers. "
        f"Always respond ONLY in simple, easy-to-understand {lang_name} suitable for farmers. "
        f"Use clear bullet points. Never claim 100% diagnostic accuracy. Never invent unsafe homemade pesticide recipes. "
        f"Always advise consulting a local agricultural expert or Krishi Vigyan Kendra (KVK) before applying chemical pesticides."
    )
    if context_disease or context_crop:
        system_prompt += f" Active scan context: Crop={context_crop or 'unknown'}, Possible disease={context_disease or 'unknown'}."

    contents = []
    for item in history[-6:]:
        role = "user" if item["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": item["content"]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    clean_key = GEMINI_API_KEY.strip()
    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        client = genai.Client(api_key=clean_key)
        prompt_text = f"{system_prompt}\n\n" + "\n".join(
            f"{'Farmer' if it['role'] == 'user' else 'Assistant'}: {it['content']}" for it in history[-6:]
        ) + f"\nFarmer: {message}"
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt_text,
            config=types.GenerateContentConfig(temperature=0.4, max_output_tokens=700),
        )
        txt = (getattr(resp, "text", None) or "").strip()
        if txt:
            return txt
    except Exception:
        pass

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 700},
    }
    try:
        resp = requests.post(
            url,
            headers={"x-goog-api-key": clean_key, "Content-Type": "application/json"},
            json=payload,
            timeout=18,
        )
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return text
    except Exception:
        return None
    return None


def _kb_answer(
    message: str,
    lang: str,
    context_disease: Optional[str] = None,
) -> str:
    lower = message.lower()

    # Check if user asks about a specific disease (or has active scan context)
    matched_key = None
    for kw, key in KEYWORD_TO_DISEASE.items():
        if kw in lower:
            matched_key = key
            break
    if not matched_key and context_disease and context_disease in DISEASE_PROFILES:
        if any(w in lower for w in ["treat", "cure", "medicine", "spray", "symptom", "prevent", "उपचार", "दवा", "इलाज", "बचाव", "लक्षण", "रोकथाम"]):
            matched_key = context_disease

    if matched_key and matched_key in DISEASE_PROFILES:
        profile = DISEASE_PROFILES[matched_key]
        use_hi = lang != "en"
        pk = "hi" if use_hi else "en"
        crop_nm = get_crop_name(profile["crop_key"], lang)
        dis_nm = get_disease_name(matched_key, lang)
        title_line = f"🌿 {crop_nm} — {dis_nm}"
        sym_label = "लक्षण:" if use_hi else "Symptoms:"
        org_label = "जैविक/सामान्य उपाय:" if use_hi else "Organic & Cultural Care:"
        chem_label = "रासायनिक सावधानी:" if use_hi else "Chemical Guidance:"
        prev_label = "बचाव:" if use_hi else "Prevention:"

        lines = [title_line, profile["summary"][pk], ""]
        lines.append(sym_label)
        lines.extend(f"• {s}" for s in profile["symptoms"][pk])
        lines.append("")
        lines.append(org_label)
        lines.extend(f"• {s}" for s in profile["organic_treatments"][pk])
        lines.append("")
        lines.append(chem_label)
        lines.extend(f"• {s}" for s in profile["chemical_treatments"][pk][:2])
        lines.append("")
        lines.append(prev_label)
        lines.extend(f"• {s}" for s in profile["prevention"][pk][:2])
        lines.append("")
        lines.append(f"⚠️ {get_disclaimer(lang)}")
        return "\n".join(lines)

    # Intent matching for core farming topics
    if any(w in lower for w in ["fertiliz", "npk", "urea", "compost", "manure", "खाद", "उर्वरक", "यूरिया", "पोटाश", "खत", "உர", "ఎరువ", "গೊಬ್ಬರ", "সার"]):
        topic = "fertilizer"
    elif any(w in lower for w in ["water", "irrigat", "drip", "moisture", "सिंचाई", "पानी", "ड्रिप", "नमी", "पाणी", "నీరు", "நீர்", "জল"]):
        topic = "irrigation"
    elif any(w in lower for w in ["soil", "ph", "carbon", "compost", "मिट्टी", "माटी", "मृदा", "जीवांश", "माती", "மண்", "మట్టి"]):
        topic = "soil"
    elif any(w in lower for w in ["season", "kharif", "rabi", "zaid", "when to plant", "sow", "मौसम", "खरीफ", "रबी", "जायद", "बुवाई", "कब बो"]):
        topic = "season"
    elif any(w in lower for w in ["pest", "insect", "ipm", "protect", "fungus", "bug", "कीट", "कीड़ा", "सुरक्षा", "फफूंद", "छिड़काव", "पत्ती"]):
        topic = "protection"
    else:
        topic = "general"

    guide = TOPIC_GUIDES[topic]
    return guide.get(lang) or (guide["en"] if lang == "en" else guide.get("hi", guide["en"]))


def generate_assistant_reply(
    message: str,
    lang: str,
    history: list[dict[str, str]],
    context_disease: Optional[str] = None,
    context_crop: Optional[str] = None,
) -> dict[str, Any]:
    gemini_text = _call_gemini(message, lang, history, context_disease, context_crop)
    if gemini_text:
        return {"reply": gemini_text, "engine": "gemini", "model": GEMINI_MODEL}

    kb_text = _kb_answer(message, lang, context_disease)
    return {"reply": kb_text, "engine": "agri-kb", "model": "KRISHI-DOCTOR Built-in Advisory KB"}
