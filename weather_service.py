import requests


# ============================================================
# LOCATION SEARCH
# ============================================================

def get_location(place_name):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": place_name,
        "count": 1,
        "language": "en",
        "format": "json",
        "countryCode": "IN"
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    if "results" not in data or not data["results"]:
        return None

    location = data["results"][0]

    return {
        "name": location.get("name"),
        "state": location.get("admin1"),
        "country": location.get("country"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude")
    }


# ============================================================
# WEATHER
# ============================================================

def get_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {

        "latitude": latitude,

        "longitude": longitude,

        "current": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "rain",
            "weather_code",
            "wind_speed_10m"
        ]),

        "timezone": "auto",

        "forecast_days": 1
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    current = data.get("current", {})

    return {
        "temperature": current.get(
            "temperature_2m"
        ),

        "humidity": current.get(
            "relative_humidity_2m"
        ),

        "feels_like": current.get(
            "apparent_temperature"
        ),

        "precipitation": current.get(
            "precipitation"
        ),

        "rain": current.get(
            "rain"
        ),

        "wind_speed": current.get(
            "wind_speed_10m"
        ),

        "weather_code": current.get(
            "weather_code"
        ),

        "time": current.get(
            "time"
        )
    }


# ============================================================
# WEATHER DESCRIPTION
# ============================================================

def weather_description(code):

    weather_codes = {

        0: "☀️ Clear Sky",

        1: "🌤️ Mainly Clear",

        2: "⛅ Partly Cloudy",

        3: "☁️ Overcast",

        45: "🌫️ Fog",

        48: "🌫️ Depositing Rime Fog",

        51: "🌦️ Light Drizzle",

        53: "🌦️ Moderate Drizzle",

        55: "🌧️ Dense Drizzle",

        61: "🌧️ Light Rain",

        63: "🌧️ Moderate Rain",

        65: "🌧️ Heavy Rain",

        71: "❄️ Light Snow",

        73: "❄️ Moderate Snow",

        75: "❄️ Heavy Snow",

        80: "🌦️ Light Rain Showers",

        81: "🌧️ Moderate Rain Showers",

        82: "⛈️ Heavy Rain Showers",

        95: "⛈️ Thunderstorm",

        96: "⛈️ Thunderstorm + Hail",

        99: "⛈️ Thunderstorm + Heavy Hail"
    }

    return weather_codes.get(
        code,
        "🌤️ Weather information"
    )


# ============================================================
# FARMER WEATHER ADVICE
# ============================================================

def get_weather_advice(
    temperature,
    humidity,
    rain
):

    advice = []

    # --------------------------------------------------------
    # HIGH HUMIDITY
    # --------------------------------------------------------

    if humidity is not None and humidity >= 80:

        advice.append(
            "💧 Humidity काफी ज्यादा है। "
            "पत्तियों पर लंबे समय तक नमी रहने से "
            "कुछ fungal diseases का risk बढ़ सकता है।"
        )

    # --------------------------------------------------------
    # RAIN
    # --------------------------------------------------------

    if rain is not None and rain > 0:

        advice.append(
            "🌧️ अभी बारिश/वर्षा दर्ज हुई है। "
            "अनावश्यक irrigation से बचें।"
        )

    # --------------------------------------------------------
    # HIGH TEMPERATURE
    # --------------------------------------------------------

    if temperature is not None and temperature >= 35:

        advice.append(
            "🌡️ Temperature काफी ज्यादा है। "
            "फसल में heat stress के signs monitor करें।"
        )

    # --------------------------------------------------------
    # LOW TEMPERATURE
    # --------------------------------------------------------

    if temperature is not None and temperature <= 10:

        advice.append(
            "🥶 Temperature कम है। "
            "ठंड से sensitive crops को monitor करें।"
        )

    # --------------------------------------------------------
    # NORMAL
    # --------------------------------------------------------

    if not advice:

        advice.append(
            "🌱 अभी weather conditions में "
            "कोई बड़ा सामान्य alert नहीं मिला। "
            "फसल की नियमित monitoring करते रहें।"
        )

    return advice