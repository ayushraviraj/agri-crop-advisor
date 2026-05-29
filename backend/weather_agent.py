import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city: str) -> dict:
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        # Check if the expected data exists
        if "main" not in data:
            return {
                "temperature": "N/A",
                "humidity": "N/A",
                "wind_speed": "N/A",
                "condition": "Unknown"
            }

        return {
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "condition": data["weather"][0]["main"]
        }

    except Exception as e:
        print(f"Weather API Error: {e}")
        return {
            "temperature": "N/A",
            "humidity": "N/A",
            "wind_speed": "N/A",
            "condition": "Unknown"
        }