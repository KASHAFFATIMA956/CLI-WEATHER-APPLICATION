from flask import Flask, render_template, request
import requests

app = Flask(__name__)

API_KEY = "044934ec794882e502539cb721bb34f2"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# Supported Pakistan cities
PAKISTAN_CITIES = [
    "Karachi","Lahore","Islamabad","Rawalpindi","Faisalabad",
    "Multan","Peshawar","Quetta","Hyderabad","Sialkot","Gujranwala","Jamshoro"
]

def get_theme_color(condition):
    condition = condition.lower()
    if any(c in condition for c in ["clear", "sun", "warm"]):
        return "linear-gradient(135deg, #f9e79f, #f1c40f)"
    elif any(c in condition for c in ["rain", "drizzle", "moisture", "storm"]):
        return "linear-gradient(135deg, #1f3c88, #34495e)"
    elif any(c in condition for c in ["extreme", "tornado", "snowstorm", "alert"]):
        return "linear-gradient(135deg, #e74c3c, #c0392b)"
    else:
        return "linear-gradient(135deg, #2f2f2f, #121212)"


# ✅ NEW FUNCTION (Image Background)
def get_background_image(condition):
    condition = condition.lower()

    if "clear" in condition:
        return "clear.jpg"
    elif "rain" in condition or "drizzle" in condition:
        return "rain.jpg"
    elif "cloud" in condition:
        return "clouds.jpg"
    elif "snow" in condition:
        return "snow.jpg"
    else:
        return None


@app.route("/", methods=["GET","POST"])
def index():
    weather_data = None
    error = None
    theme = "linear-gradient(135deg,#121212,#1c1c1c)"
    bg_image = None   # ✅ NEW VARIABLE

    if request.method == "POST":
        city = request.form.get("city", "").strip().title()

        if not city:
            error = "Please select a city."

        elif city not in PAKISTAN_CITIES:
            error = f"City '{city}' is not supported."

        else:
            params = {"q": city, "appid": API_KEY, "units": "metric"}

            try:
                response = requests.get(BASE_URL, params=params)
                data = response.json()

                if data.get("cod") != 200:
                    error = f"City '{city}' not found in API!"

                else:
                    weather_data = {
                        "city": data['name'],
                        "country": data['sys']['country'],
                        "temp": data['main']['temp'],
                        "feels_like": data['main']['feels_like'],
                        "humidity": data['main']['humidity'],
                        "condition": data['weather'][0]['description'].title(),
                        "wind": data['wind']['speed']
                    }

                    theme = get_theme_color(weather_data["condition"])
                    bg_image = get_background_image(weather_data["condition"])  # ✅ IMAGE SET

            except requests.exceptions.RequestException:
                error = "Network error! Please check your connection."

    return render_template(
        "index.html",
        weather=weather_data,
        error=error,
        theme=theme,
        bg_image=bg_image,   # ✅ SEND IMAGE TO HTML
        pakistani_cities=PAKISTAN_CITIES
    )


if __name__ == "__main__":
    app.run(debug=True)