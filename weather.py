import os
from collections import Counter, defaultdict

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


def get_weather_forecast(city):
    """Get a 5-day weather summary for a city from OpenWeather."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
    except requests.RequestException:
        return "Weather data unavailable (network problem)."

    if response.status_code == 401:
        return "Weather data unavailable (API key not active yet - new keys can take up to 2 hours)."
    if response.status_code == 404:
        return f"Weather data unavailable (city '{city}' not found)."
    if response.status_code != 200:
        return f"Weather data unavailable (error {response.status_code})."

    # The API gives a forecast every 3 hours, so group them by date
    days = defaultdict(list)
    for item in response.json()["list"]:
        date = item["dt_txt"].split(" ")[0]
        days[date].append(item)

    # Build a one-line summary for each day
    lines = []
    for date, items in days.items():
        temps = [i["main"]["temp"] for i in items]
        conditions = Counter(i["weather"][0]["description"] for i in items)
        rain_chance = max(i.get("pop", 0) for i in items) * 100
        lines.append(
            f"{date}: {min(temps):.0f}-{max(temps):.0f}°C, "
            f"{conditions.most_common(1)[0][0]}, rain chance {rain_chance:.0f}%"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(get_weather_forecast("Paris"))