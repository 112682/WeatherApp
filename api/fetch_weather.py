
import requests


API_KEY = "237f24b1ad8f362d80dbbb82ddf3665b"

def get_weather(city: str):

    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": API_KEY, "units": "metric"}

    try:
        resp = requests.get(base_url, params=params, timeout=10)
        data = resp.json()
    except Exception as e:
        return {"error": f"Request error: {e}"}

    if resp.status_code != 200:
        
        return {"error": data.get("message", "API error")}

    weather_data = {
        "city": data.get("name"),
        "temperature": data["main"]["temp"],
        "temp_min": data["main"]["temp_min"],
        "temp_max": data["main"]["temp_max"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "wind_speed": data.get("wind", {}).get("speed", 0),
        "condition": data["weather"][0]["description"].capitalize(),
        "icon": data["weather"][0]["icon"],
    }
    return weather_data
