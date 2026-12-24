# ============================================================
# AI KISAN DOCTOR
# WEATHER + DISEASE RISK ENGINE
# ============================================================


# ============================================================
# DISEASE CATEGORY
# ============================================================

FUNGAL_DISEASES = {

    "Tomato_Late_blight",
    "Tomato_Early_blight",
    "Tomato_Leaf_Mold",
    "Tomato_Septoria_leaf_spot",
    "Tomato__Target_Spot",

    "Potato___Early_blight",
    "Potato___Late_blight"
}


BACTERIAL_DISEASES = {

    "Tomato_Bacterial_spot",
    "Pepper__bell___Bacterial_spot"
}


VIRAL_DISEASES = {

    "Tomato__Tomato_mosaic_virus",
    "Tomato__Tomato_YellowLeaf__Curl_Virus"
}


PEST_DAMAGE = {

    "Tomato_Spider_mites_Two_spotted_spider_mite"
}


# ============================================================
# WEATHER RISK
# ============================================================

def calculate_weather_risk(
    temperature,
    humidity,
    rain
):

    score = 0

    reasons = []


    # --------------------------------------------------------
    # HUMIDITY
    # --------------------------------------------------------

    if humidity is not None:

        if humidity >= 85:

            score += 3

            reasons.append(
                "Humidity बहुत ज्यादा है।"
            )

        elif humidity >= 75:

            score += 2

            reasons.append(
                "Humidity ज्यादा है।"
            )

        elif humidity >= 65:

            score += 1

            reasons.append(
                "Humidity मध्यम है।"
            )


    # --------------------------------------------------------
    # RAIN
    # --------------------------------------------------------

    if rain is not None:

        if rain > 5:

            score += 3

            reasons.append(
                "हाल में बारिश ज्यादा दर्ज हुई है।"
            )

        elif rain > 0:

            score += 2

            reasons.append(
                "हाल में बारिश दर्ज हुई है।"
            )


    # --------------------------------------------------------
    # TEMPERATURE
    # --------------------------------------------------------

    if temperature is not None:

        if 15 <= temperature <= 30:

            score += 1

            reasons.append(
                "Temperature कई fungal diseases "
                "के लिए अनुकूल हो सकता है।"
            )


    # --------------------------------------------------------
    # RISK LEVEL
    # --------------------------------------------------------

    if score >= 6:

        level = "High"

    elif score >= 3:

        level = "Moderate"

    else:

        level = "Low"


    return {
        "level": level,
        "score": score,
        "reasons": reasons
    }


# ============================================================
# DISEASE-SPECIFIC RISK
# ============================================================

def calculate_disease_risk(
    prediction,
    temperature,
    humidity,
    rain
):

    weather = calculate_weather_risk(
        temperature,
        humidity,
        rain
    )


    level = weather["level"]

    reasons = list(
        weather["reasons"]
    )


    # ========================================================
    # FUNGAL DISEASE
    # ========================================================

    if prediction in FUNGAL_DISEASES:

        if humidity is not None:

            if humidity >= 80:

                level = "High"

                reasons.append(
                    "Detected disease fungal category में है "
                    "और humidity बहुत ज्यादा है।"
                )

            elif humidity >= 70:

                if level == "Low":

                    level = "Moderate"

                reasons.append(
                    "Detected fungal disease के साथ "
                    "humidity elevated है।"
                )


    # ========================================================
    # BACTERIAL DISEASE
    # ========================================================

    elif prediction in BACTERIAL_DISEASES:

        if humidity is not None and humidity >= 80:

            if level == "Low":

                level = "Moderate"

            reasons.append(
                "High humidity bacterial disease "
                "management के लिए ध्यान देने योग्य है।"
            )


        if rain is not None and rain > 0:

            reasons.append(
                "Rain/leaf wetness के कारण plant monitoring "
                "पर ध्यान दें।"
            )


    # ========================================================
    # VIRAL DISEASE
    # ========================================================

    elif prediction in VIRAL_DISEASES:

        reasons.append(
            "Weather अकेले viral disease का कारण "
            "confirm नहीं करता।"
        )

        reasons.append(
            "Insect vectors और infected plant material "
            "की monitoring महत्वपूर्ण है।"
        )


    # ========================================================
    # PEST DAMAGE
    # ========================================================

    elif prediction in PEST_DAMAGE:

        reasons.append(
            "पत्तियों के नीचे pest population की "
            "regular monitoring करें।"
        )

        if temperature is not None and temperature >= 30:

            reasons.append(
                "गर्म conditions में mite activity "
                "बढ़ सकती है।"
            )


    # ========================================================
    # HEALTHY
    # ========================================================

    elif (
        prediction.endswith("healthy")
    ):

        if level == "High":

            level = "Moderate"

        reasons.append(
            "Leaf अभी healthy class में predict हुई है, "
            "लेकिन मौसम की monitoring जारी रखें।"
        )


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {
        "level": level,
        "score": weather["score"],
        "reasons": reasons
    }


# ============================================================
# HUMAN-FRIENDLY MESSAGE
# ============================================================

def get_risk_message(level):

    if level == "High":

        return (
            "⚠️ High Risk: वर्तमान weather conditions "
            "में extra monitoring की जरूरत है।"
        )


    if level == "Moderate":

        return (
            "🟠 Moderate Risk: फसल की नियमित monitoring "
            "करें और leaf wetness पर ध्यान दें।"
        )


    return (
        "🟢 Low Risk: अभी weather-based risk कम दिखाई "
        "दे रहा है। नियमित crop monitoring जारी रखें।"
    )