import json
import torch
import streamlit as st

from PIL import Image
from torchvision import models, transforms

from advice_engine import get_farmer_advice

from weather_service import (
    get_location,
    get_weather,
    weather_description,
    get_weather_advice
)

from weather_risk import (
    calculate_disease_risk,
    get_risk_message
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Kisan Doctor",
    page_icon="🌾",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.hero {
    text-align: center;
    padding: 20px 10px 10px 10px;
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 5px;
}

.hero-subtitle {
    font-size: 18px;
    color: #666;
}

.feature-card {
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #e5e5e5;
    text-align: center;
    background: #ffffff;
    min-height: 120px;
}

.result-card {
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e5e5e5;
    background: #ffffff;
    margin-top: 15px;
}

.disease-title {
    font-size: 28px;
    font-weight: 750;
}

.footer {
    text-align: center;
    color: #777;
    padding: 25px 0;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SETTINGS
# ============================================================

MODEL_PATH = "model/crop_disease_model.pth"
CLASS_PATH = "model/class_names.json"

IMG_SIZE = 224

CONFIDENCE_THRESHOLD = 0.70


# ============================================================
# DISEASE DATABASE
# ============================================================

DISEASE_INFO = {

    "Tomato_Late_blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "hindi": "लेट ब्लाइट",
        "symptoms": [
            "पत्तियों पर गहरे भूरे या काले धब्बे दिखाई दे सकते हैं।",
            "नमी और ठंडे मौसम में बीमारी तेजी से फैल सकती है।",
            "बहुत प्रभावित पत्तियां सूख सकती हैं।"
        ],
        "prevention": [
            "पत्तियों पर लंबे समय तक नमी न रहने दें।",
            "पौधों के बीच उचित दूरी रखें।",
            "बहुत प्रभावित पौधों के हिस्सों को हटाएं।",
            "खेत में हवा का अच्छा संचार रखें।"
        ],
        "care": [
            "पौधों की नियमित जांच करें।",
            "अनावश्यक overhead irrigation से बचें।",
            "स्थानीय कृषि विशेषज्ञ की सलाह के अनुसार disease management करें।"
        ]
    },

    "Tomato_Early_blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "hindi": "अर्ली ब्लाइट",
        "symptoms": [
            "पुरानी पत्तियों पर भूरे धब्बे दिखाई दे सकते हैं।",
            "धब्बों में गोल-गोल rings दिखाई दे सकती हैं।",
            "ज्यादा प्रभावित पत्तियां पीली होकर गिर सकती हैं।"
        ],
        "prevention": [
            "प्रभावित पत्तियों को हटाएं।",
            "पौधों के बीच उचित दूरी रखें।",
            "पत्तियों को अनावश्यक रूप से गीला न रखें।",
            "खेत की सफाई रखें।"
        ],
        "care": [
            "पुरानी पत्तियों की नियमित जांच करें।",
            "पौधों की उचित देखभाल करें।",
            "स्थानीय कृषि सलाह का पालन करें।"
        ]
    },

    "Tomato_Bacterial_spot": {
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "hindi": "बैक्टीरियल स्पॉट",
        "symptoms": [
            "पत्तियों पर छोटे गहरे धब्बे दिखाई दे सकते हैं।",
            "धब्बे समय के साथ बड़े हो सकते हैं।",
            "गंभीर स्थिति में फलों पर भी धब्बे दिखाई दे सकते हैं।"
        ],
        "prevention": [
            "स्वस्थ planting material का उपयोग करें।",
            "खेत की साफ-सफाई रखें।",
            "अनावश्यक overhead irrigation से बचें।",
            "गीले पौधों को छूने से बचें।"
        ],
        "care": [
            "नई growth को monitor करें।",
            "बहुत प्रभावित plant material हटाएं।",
            "स्थानीय कृषि विशेषज्ञ की सलाह लें।"
        ]
    },

    "Tomato_Leaf_Mold": {
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "hindi": "लीफ मोल्ड",
        "symptoms": [
            "पत्तियों के ऊपर पीले patches दिखाई दे सकते हैं।",
            "पत्तियों के नीचे olive/gray growth दिखाई दे सकती है।",
            "ज्यादा humidity में बीमारी बढ़ सकती है।"
        ],
        "prevention": [
            "पौधों के बीच हवा का circulation अच्छा रखें।",
            "अत्यधिक humidity से बचें।",
            "अनावश्यक overhead irrigation न करें।"
        ],
        "care": [
            "बहुत प्रभावित पत्तियों को हटाएं।",
            "पौधों को उचित दूरी पर रखें।",
            "नमी और पत्तियों की wetness monitor करें।"
        ]
    },

    "Tomato_Septoria_leaf_spot": {
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "hindi": "सेप्टोरिया लीफ स्पॉट",
        "symptoms": [
            "पुरानी पत्तियों पर छोटे गोल धब्बे दिखाई दे सकते हैं।",
            "धब्बों के किनारे गहरे हो सकते हैं।",
            "प्रभावित पत्तियां पीली होकर गिर सकती हैं।"
        ],
        "prevention": [
            "प्रभावित पत्तियों को हटाएं।",
            "खेत को साफ रखें।",
            "अनावश्यक overhead irrigation से बचें।",
            "पौधों के बीच उचित दूरी रखें।"
        ],
        "care": [
            "नीचे की पत्तियों की नियमित जांच करें।",
            "बहुत प्रभावित foliage हटाएं।",
            "स्थानीय agricultural guidance का पालन करें।"
        ]
    },

    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mite",
        "hindi": "स्पाइडर माइट",
        "symptoms": [
            "पत्तियों पर छोटे-छोटे पीले dots दिखाई दे सकते हैं।",
            "पत्तियां पीली या bronze हो सकती हैं।",
            "ज्यादा infestation में fine webbing दिखाई दे सकती है।"
        ],
        "prevention": [
            "पत्तियों के नीचे नियमित जांच करें।",
            "पौधों को stress में जाने से बचाएं।",
            "नियमित monitoring करें।"
        ],
        "care": [
            "mite population monitor करें।",
            "बहुत damaged leaves को हटाएं।",
            "स्थानीय pest-management guidance का पालन करें।"
        ]
    },

    "Tomato__Target_Spot": {
        "crop": "Tomato",
        "disease": "Target Spot",
        "hindi": "टारगेट स्पॉट",
        "symptoms": [
            "पत्तियों पर गोल भूरे lesions दिखाई दे सकते हैं।",
            "lesions में ring-like pattern हो सकता है।",
            "गंभीर infection में पत्तियां गिर सकती हैं।"
        ],
        "prevention": [
            "हवा का अच्छा circulation रखें।",
            "पत्तियों को लंबे समय तक गीला न रहने दें।",
            "बहुत प्रभावित plant material हटाएं।"
        ],
        "care": [
            "पत्तियों की नियमित जांच करें।",
            "खेत की सफाई रखें।",
            "स्थानीय disease-management guidance लें।"
        ]
    },

    "Tomato__Tomato_mosaic_virus": {
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus",
        "hindi": "टोमेटो मोज़ेक वायरस",
        "symptoms": [
            "पत्तियों पर light और dark green pattern दिखाई दे सकता है।",
            "पत्तियां मुड़ या deform हो सकती हैं।",
            "पौधे की growth कम हो सकती है।"
        ],
        "prevention": [
            "साफ tools का इस्तेमाल करें।",
            "स्वस्थ planting material का उपयोग करें।",
            "पौधों को अनावश्यक रूप से न छुएं।"
        ],
        "care": [
            "suspected infected plants को अलग रखें।",
            "अच्छी sanitation रखें।",
            "स्थानीय कृषि सलाह लें।"
        ]
    },

    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus",
        "hindi": "टोमेटो येलो लीफ कर्ल वायरस",
        "symptoms": [
            "पत्तियां ऊपर की तरफ curl हो सकती हैं।",
            "पत्तियां पीली हो सकती हैं।",
            "पौधे की growth रुक सकती है।"
        ],
        "prevention": [
            "whiteflies जैसे insect vectors की monitoring करें।",
            "स्वस्थ planting material इस्तेमाल करें।",
            "field hygiene बनाए रखें।"
        ],
        "care": [
            "नई growth की नियमित जांच करें।",
            "स्थानीय guidance के अनुसार vector management करें।",
            "बहुत प्रभावित पौधों को उचित तरीके से हटाएं।"
        ]
    },

    "Potato___Early_blight": {
        "crop": "Potato",
        "disease": "Early Blight",
        "hindi": "अर्ली ब्लाइट",
        "symptoms": [
            "पत्तियों पर dark brown lesions दिखाई दे सकते हैं।",
            "धब्बों में concentric rings हो सकती हैं।",
            "पुरानी पत्तियां पहले प्रभावित हो सकती हैं।"
        ],
        "prevention": [
            "खेत की सफाई रखें।",
            "पत्तियों को अनावश्यक रूप से गीला न रखें।",
            "पौधों को उचित nutrition दें।"
        ],
        "care": [
            "पुरानी पत्तियों की जांच करें।",
            "बहुत प्रभावित foliage हटाएं।",
            "स्थानीय agricultural guidance लें।"
        ]
    },

    "Potato___Late_blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "hindi": "लेट ब्लाइट",
        "symptoms": [
            "पत्तियों पर dark water-soaked patches दिखाई दे सकते हैं।",
            "lesions तेजी से फैल सकते हैं।",
            "ज्यादा humidity में बीमारी बढ़ सकती है।"
        ],
        "prevention": [
            "पत्तियों पर लंबे समय तक नमी न रहने दें।",
            "खेत को साफ रखें।",
            "अनुकूल मौसम में plants की ज्यादा monitoring करें।"
        ],
        "care": [
            "बहुत प्रभावित plant material हटाएं।",
            "disease progression monitor करें।",
            "स्थानीय कृषि guidance का पालन करें।"
        ]
    },

    "Pepper__bell___Bacterial_spot": {
        "crop": "Bell Pepper",
        "disease": "Bacterial Spot",
        "hindi": "बैक्टीरियल स्पॉट",
        "symptoms": [
            "पत्तियों पर छोटे dark spots दिखाई दे सकते हैं।",
            "spots बड़े हो सकते हैं।",
            "गंभीर स्थिति में fruit पर भी spots हो सकते हैं।"
        ],
        "prevention": [
            "स्वस्थ planting material इस्तेमाल करें।",
            "field sanitation रखें।",
            "अनावश्यक overhead irrigation से बचें।"
        ],
        "care": [
            "नई growth monitor करें।",
            "affected plant material हटाएं।",
            "स्थानीय agricultural guidance लें।"
        ]
    }
}


# ============================================================
# HEALTHY CLASSES
# ============================================================

HEALTHY_CLASSES = {
    "Pepper__bell___healthy": "Bell Pepper",
    "Potato___healthy": "Potato",
    "Tomato_healthy": "Tomato"
}


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    with open(
        CLASS_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        class_names = json.load(file)

    model = models.mobilenet_v3_small(
        weights=None
    )

    in_features = model.classifier[-1].in_features

    model.classifier[-1] = torch.nn.Linear(
        in_features,
        len(class_names)
    )

    model.load_state_dict(
        torch.load(
            MODEL_PATH,
            map_location="cpu"
        )
    )

    model.eval()

    return model, class_names


# ============================================================
# IMAGE TRANSFORM
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (IMG_SIZE, IMG_SIZE)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="hero">

<div class="hero-title">
🌾 AI Kisan Doctor
</div>

<div class="hero-subtitle">
फसल की पत्ती की फोटो भेजें और AI से बीमारी की पहचान करें
</div>

</div>
""", unsafe_allow_html=True)

st.info(
    "📸 सबसे अच्छी accuracy के लिए पत्ती की साफ और close-up फोटो लें।"
)


# ============================================================
# WEATHER & LOCATION
# ============================================================

st.subheader("📍 किसान Weather Assistant")

location_name = st.text_input(
    "अपने गाँव / शहर का नाम डालें",
    placeholder="जैसे: Greater Noida"
)


if st.button(
    "🌦️ Weather Check करें",
    use_container_width=True
):

    if not location_name.strip():

        st.warning(
            "कृपया पहले अपने गाँव या शहर का नाम डालें।"
        )

    else:

        try:

            with st.spinner(
                "🌍 Location और weather check हो रहा है..."
            ):

                location = get_location(
                    location_name.strip()
                )

            if location is None:

                st.error(
                    "❌ Location नहीं मिला। "
                    "कृपया सही गाँव/शहर का नाम डालें।"
                )

            else:

                weather = get_weather(
                    location["latitude"],
                    location["longitude"]
                )

                st.session_state["weather"] = weather

                st.success(
                    f"📍 {location['name']}, "
                    f"{location['state']}"
                )

                st.caption(
                    f"🕒 Weather time: "
                    f"{weather['time']}"
                )

                description = weather_description(
                    weather["weather_code"]
                )

                st.markdown(
                    f"### {description}"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "🌡️ Temperature",
                        f"{weather['temperature']} °C"
                    )

                    st.metric(
                        "💧 Humidity",
                        f"{weather['humidity']}%"
                    )

                with col2:

                    st.metric(
                        "🌡️ Feels Like",
                        f"{weather['feels_like']} °C"
                    )

                    st.metric(
                        "💨 Wind",
                        f"{weather['wind_speed']} km/h"
                    )

                st.metric(
                    "🌧️ Rain",
                    f"{weather['rain']} mm"
                )

                advice = get_weather_advice(
                    weather["temperature"],
                    weather["humidity"],
                    weather["rain"]
                )

                st.markdown(
                    "### 🌾 Farmer Weather Advice"
                )

                for item in advice:

                    if (
                        weather["humidity"] is not None
                        and weather["humidity"] >= 80
                    ):

                        st.warning(item)

                    else:

                        st.info(item)

        except Exception as error:

            st.error(
                "❌ Weather service में problem आई।"
            )

            st.code(
                str(error)
            )


# ============================================================
# FEATURES
# ============================================================

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown("""
    <div class="feature-card">
    📸<br>
    <b>Photo Analysis</b><br>
    पत्ती की फोटो जांचें
    </div>
    """, unsafe_allow_html=True)


with col2:

    st.markdown("""
    <div class="feature-card">
    🦠<br>
    <b>Disease Detection</b><br>
    संभावित बीमारी पहचानें
    </div>
    """, unsafe_allow_html=True)


with col3:

    st.markdown("""
    <div class="feature-card">
    🌿<br>
    <b>Crop Guidance</b><br>
    बचाव की जानकारी पाएं
    </div>
    """, unsafe_allow_html=True)


st.write("")


# ============================================================
# INPUT METHOD
# ============================================================

st.subheader("📷 फोटो कैसे देना चाहते हैं?")


input_method = st.radio(
    "एक विकल्प चुनें:",
    [
        "📤 Gallery से Photo Upload",
        "📷 Camera से Photo लें"
    ],
    horizontal=True
)


image_file = None


if input_method == "📤 Gallery से Photo Upload":

    image_file = st.file_uploader(
        "Leaf Photo चुनें",
        type=[
            "jpg",
            "jpeg",
            "png"
        ]
    )

else:

    image_file = st.camera_input(
        "Leaf की Photo लें"
    )


# ============================================================
# IMAGE DISPLAY
# ============================================================

if image_file is not None:

    image = Image.open(
        image_file
    ).convert("RGB")

    st.subheader("🖼️ आपकी Photo")

    st.image(
        image,
        use_container_width=True
    )


    # ========================================================
    # CHECK BUTTON
    # ========================================================

    check = st.button(
        "🔍 बीमारी Check करें",
        type="primary",
        use_container_width=True
    )


    if check:

        with st.spinner(
            "🤖 AI आपकी फसल की फोटो जांच रहा है..."
        ):

            try:

                # ------------------------------------------------
                # LOAD MODEL
                # ------------------------------------------------

                model, class_names = load_model()


                # ------------------------------------------------
                # PREPARE IMAGE
                # ------------------------------------------------

                image_tensor = transform(
                    image
                ).unsqueeze(0)


                # ------------------------------------------------
                # PREDICTION
                # ------------------------------------------------

                with torch.no_grad():

                    output = model(
                        image_tensor
                    )

                    probabilities = torch.softmax(
                        output,
                        dim=1
                    )

                    confidence, predicted = torch.max(
                        probabilities,
                        1
                    )


                predicted_index = predicted.item()

                confidence_value = confidence.item()

                prediction = class_names[
                    predicted_index
                ]


                # ====================================================
                # LOW CONFIDENCE
                # ====================================================

                if confidence_value < CONFIDENCE_THRESHOLD:

                    st.warning(
                        f"⚠️ AI Confidence: "
                        f"{confidence_value * 100:.1f}%"
                    )

                    st.error(
                        "AI इस फोटो से बीमारी को "
                        "विश्वसनीय तरीके से पहचान नहीं पाया।"
                    )

                    st.markdown("""
                    ### 📸 बेहतर Result के लिए

                    - पत्ती की close-up photo लें
                    - अच्छी रोशनी में photo लें
                    - पूरी पत्ती frame में रखें
                    - background कम रखें
                    - धुंधली photo न भेजें
                    """)

                    st.caption(
                        "⚠️ इस result को final diagnosis न मानें।"
                    )


                # ====================================================
                # HEALTHY
                # ====================================================

                elif prediction in HEALTHY_CLASSES:

                    crop_name = HEALTHY_CLASSES[
                        prediction
                    ]

                    st.success(
                        "✅ पत्ती Healthy दिखाई दे रही है"
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        st.metric(
                            "🌾 Crop",
                            crop_name
                        )

                    with col2:

                        st.metric(
                            "🎯 Confidence",
                            f"{confidence_value * 100:.1f}%"
                        )

                    st.info(
                        "AI को इस फोटो में known disease "
                        "के strong signs नहीं मिले।"
                    )


                # ====================================================
                # DISEASE
                # ====================================================

                else:

                    info = DISEASE_INFO.get(
                        prediction
                    )


                    if info is None:

                        st.warning(
                            "AI ने एक disease class detect की, "
                            "लेकिन detailed information available नहीं है।"
                        )

                        st.write(
                            prediction
                        )


                    else:

                        st.success(
                            "🦠 संभावित बीमारी मिली"
                        )


                        # ------------------------------------------------
                        # DISEASE CARD
                        # ------------------------------------------------

                        st.markdown(
                            f"""
                            <div class="result-card">

                            <div class="disease-title">
                            🦠 {info['disease']}
                            </div>

                            <p>
                            🇮🇳 {info['hindi']}
                            </p>

                            </div>
                            """,
                            unsafe_allow_html=True
                        )


                        col1, col2 = st.columns(2)


                        with col1:

                            st.metric(
                                "🌾 Crop",
                                info["crop"]
                            )


                        with col2:

                            st.metric(
                                "🎯 Confidence",
                                f"{confidence_value * 100:.1f}%"
                            )


                        # ====================================================
                        # WEATHER RISK
                        # ====================================================

                        risk_result = None

                        risk_level = None


                        if (
                            "weather" in st.session_state
                            and st.session_state["weather"] is not None
                        ):

                            weather_data = st.session_state[
                                "weather"
                            ]


                            try:

                                risk_result = calculate_disease_risk(
                                    prediction,
                                    weather_data["temperature"],
                                    weather_data["humidity"],
                                    weather_data["rain"]
                                )


                            except Exception as risk_error:

                                st.warning(
                                    "⚠️ Weather risk calculation नहीं हो पाया।"
                                )

                                st.caption(
                                    str(risk_error)
                                )


                        # ====================================================
                        # RISK CARD
                        # ====================================================

                        if risk_result is not None:

                            st.markdown(
                                "### 🧠 Weather-Based Disease Risk"
                            )


                            risk_level = risk_result[
                                "level"
                            ]


                            if risk_level == "High":

                                st.error(
                                    "🔴 HIGH RISK"
                                )

                            elif risk_level == "Moderate":

                                st.warning(
                                    "🟠 MODERATE RISK"
                                )

                            else:

                                st.success(
                                    "🟢 LOW RISK"
                                )


                            st.write(
                                get_risk_message(
                                    risk_level
                                )
                            )


                            st.markdown(
                                "**क्यों?**"
                            )


                            for reason in risk_result[
                                "reasons"
                            ]:

                                st.write(
                                    f"• {reason}"
                                )


                        else:

                            st.info(
                                "💡 Disease risk देखने के लिए "
                                "पहले Weather Check करें।"
                            )


                        # ====================================================
                        # SYMPTOMS
                        # ====================================================

                        st.markdown(
                            "### 🔍 सामान्य लक्षण"
                        )


                        for item in info[
                            "symptoms"
                        ]:

                            st.write(
                                f"• {item}"
                            )


                        # ====================================================
                        # PREVENTION
                        # ====================================================

                        st.markdown(
                            "### 🌿 बचाव"
                        )


                        for item in info[
                            "prevention"
                        ]:

                            st.write(
                                f"• {item}"
                            )


                        # ====================================================
                        # CARE
                        # ====================================================

                        st.markdown(
                            "### 💧 फसल की देखभाल"
                        )


                        for item in info[
                            "care"
                        ]:

                            st.write(
                                f"• {item}"
                            )


                        # ====================================================
                        # FARMER ACTION PLAN
                        # ====================================================

                        st.markdown(
                            "### 🌾 किसान के लिए Action Plan"
                        )


                        if risk_result is not None:

                            farmer_advice = get_farmer_advice(
                                prediction,
                                risk_level
                            )


                            for item in farmer_advice:

                                st.info(item)


                        else:

                            st.info(
                                "💡 Weather Check करने के बाद "
                                "personalized farmer action plan "
                                "दिखाई देगा।"
                            )


                        # ====================================================
                        # SAFETY WARNING
                        # ====================================================

                        st.warning(
                            "⚠️ यह AI-based guidance है। "
                            "Pesticide/chemical treatment शुरू करने से पहले "
                            "स्थानीय कृषि विशेषज्ञ या अधिकृत कृषि सलाह से "
                            "पुष्टि करें।"
                        )


            except Exception as error:

                st.error(
                    "❌ Analysis के दौरान error आया।"
                )

                st.code(
                    str(error)
                )


# ============================================================
# FOOTER
# ============================================================

st.divider()


st.markdown("""
<div class="footer">

🌾 <b>AI Kisan Doctor</b><br>

AI-based Crop Disease Assistance System<br><br>

⚠️ AI result केवल guidance के लिए है।

</div>
""", unsafe_allow_html=True)