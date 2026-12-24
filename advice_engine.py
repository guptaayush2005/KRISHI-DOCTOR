# ============================================================
# AI KISAN DOCTOR - FARMER ADVICE ENGINE
# ============================================================

def get_farmer_advice(disease, risk_level):

    advice = []

    # --------------------------------------------------------
    # TOMATO LATE BLIGHT
    # --------------------------------------------------------

    if disease == "Tomato_Late_blight":

        advice.append("🌿 प्रभावित पत्तियों और plant parts की नियमित जांच करें।")

        advice.append(
            "💧 पत्तियों पर लंबे समय तक पानी या नमी रहने से बचाएं।"
        )

        advice.append(
            "🌬️ पौधों के बीच पर्याप्त दूरी रखें ताकि हवा का circulation अच्छा रहे।"
        )

        if risk_level == "High":

            advice.append(
                "🔴 अभी disease monitoring ज्यादा रखें क्योंकि weather risk HIGH है।"
            )

        elif risk_level == "Moderate":

            advice.append(
                "🟠 अगले कुछ दिनों तक पौधों की नियमित monitoring करें।"
            )

        else:

            advice.append(
                "🟢 वर्तमान weather के आधार पर monitoring जारी रखें।"
            )

    # --------------------------------------------------------
    # TOMATO EARLY BLIGHT
    # --------------------------------------------------------

    elif disease == "Tomato_Early_blight":

        advice.append(
            "🍅 पुरानी पत्तियों पर दिखाई देने वाले भूरे धब्बों को monitor करें।"
        )

        advice.append(
            "🌿 बहुत प्रभावित पत्तियों को हटाकर खेत की सफाई रखें।"
        )

        advice.append(
            "💧 अनावश्यक overhead irrigation से बचें।"
        )

    # --------------------------------------------------------
    # BACTERIAL SPOT
    # --------------------------------------------------------

    elif disease in [
        "Tomato_Bacterial_spot",
        "Pepper__bell___Bacterial_spot"
    ]:

        advice.append(
            "🔍 पत्तियों और फलों पर नए spots की नियमित जांच करें।"
        )

        advice.append(
            "💧 गीले पौधों को अनावश्यक रूप से छूने से बचें।"
        )

        advice.append(
            "🌱 स्वस्थ planting material और अच्छी field sanitation रखें।"
        )

    # --------------------------------------------------------
    # POTATO LATE BLIGHT
    # --------------------------------------------------------

    elif disease == "Potato___Late_blight":

        advice.append(
            "🥔 पत्तियों पर dark या water-soaked patches की monitoring करें।"
        )

        advice.append(
            "💧 खेत में अनावश्यक moisture और leaf wetness कम रखें।"
        )

        advice.append(
            "🔍 अनुकूल मौसम में crop monitoring बढ़ाएं।"
        )

    # --------------------------------------------------------
    # POTATO EARLY BLIGHT
    # --------------------------------------------------------

    elif disease == "Potato___Early_blight":

        advice.append(
            "🥔 पुरानी पत्तियों पर dark brown lesions की जांच करें।"
        )

        advice.append(
            "🌿 बहुत प्रभावित foliage को उचित तरीके से हटाएं।"
        )

        advice.append(
            "🌾 खेत की सफाई और उचित crop nutrition बनाए रखें।"
        )

    # --------------------------------------------------------
    # TOMATO LEAF MOLD
    # --------------------------------------------------------

    elif disease == "Tomato_Leaf_Mold":

        advice.append(
            "💧 greenhouse/field में excessive humidity कम रखने की कोशिश करें।"
        )

        advice.append(
            "🌬️ पौधों के बीच हवा का circulation अच्छा रखें।"
        )

        advice.append(
            "🌿 बहुत प्रभावित पत्तियों की monitoring और removal करें।"
        )

    # --------------------------------------------------------
    # SEPTORIA
    # --------------------------------------------------------

    elif disease == "Tomato_Septoria_leaf_spot":

        advice.append(
            "🔍 नीचे और पुरानी पत्तियों पर छोटे गोल spots की जांच करें।"
        )

        advice.append(
            "🌿 प्रभावित foliage को हटाकर field sanitation रखें।"
        )

        advice.append(
            "💧 अनावश्यक overhead irrigation से बचें।"
        )

    # --------------------------------------------------------
    # SPIDER MITES
    # --------------------------------------------------------

    elif disease == "Tomato_Spider_mites_Two_spotted_spider_mite":

        advice.append(
            "🔍 पत्तियों की नीचे वाली सतह पर mites और webbing की जांच करें।"
        )

        advice.append(
            "🌱 पौधों को water या अन्य environmental stress में जाने से बचाएं।"
        )

        advice.append(
            "📊 infestation को नियमित रूप से monitor करें।"
        )

    # --------------------------------------------------------
    # TARGET SPOT
    # --------------------------------------------------------

    elif disease == "Tomato__Target_Spot":

        advice.append(
            "🔍 पत्तियों पर circular/ring-like lesions की monitoring करें।"
        )

        advice.append(
            "🌬️ पौधों के बीच अच्छा air circulation रखें।"
        )

        advice.append(
            "💧 पत्तियों को लंबे समय तक wet रहने से बचाएं।"
        )

    # --------------------------------------------------------
    # MOSAIC VIRUS
    # --------------------------------------------------------

    elif disease == "Tomato__Tomato_mosaic_virus":

        advice.append(
            "🦠 suspected infected plants को ध्यान से monitor करें।"
        )

        advice.append(
            "🧼 tools और हाथों की अच्छी sanitation रखें।"
        )

        advice.append(
            "🌱 स्वस्थ planting material का उपयोग करें।"
        )

    # --------------------------------------------------------
    # YELLOW LEAF CURL VIRUS
    # --------------------------------------------------------

    elif disease == "Tomato__Tomato_YellowLeaf__Curl_Virus":

        advice.append(
            "🍃 नई growth और leaf curling की नियमित जांच करें।"
        )

        advice.append(
            "🪰 whitefly जैसे insect vectors की monitoring करें।"
        )

        advice.append(
            "🌱 field hygiene बनाए रखें।"
        )

    # --------------------------------------------------------
    # DEFAULT
    # --------------------------------------------------------

    else:

        advice.append(
            "🔍 फसल की नियमित monitoring जारी रखें।"
        )

        advice.append(
            "🌱 साफ-सफाई और उचित crop management बनाए रखें।"
        )

    # --------------------------------------------------------
    # GENERAL SAFETY
    # --------------------------------------------------------

    advice.append(
        "⚠️ किसी pesticide या chemical treatment का उपयोग करने से पहले स्थानीय कृषि विशेषज्ञ की सलाह लें।"
    )

    return advice