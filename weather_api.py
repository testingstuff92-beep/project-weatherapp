import requests
import json
import time
from pathlib import Path

CACHE_FILE = Path.home() / ".weather_cache.json"

WEATHER_DESCRIPTIONS = {
    0: "Cielo sereno",
    1: "Prevalentemente sereno",
    2: "Parzialmente nuvoloso",
    3: "Nuvoloso",
    45: "Nebbia",
    48: "Nebbia con brina",
    51: "Pioggia leggera",
    53: "Pioggia moderata",
    55: "Pioggia intensa",
    56: "Pioggia ghiacciata leggera",
    57: "Pioggia ghiacciata intensa",
    61: "Pioggia leggera",
    63: "Pioggia moderata",
    65: "Pioggia intensa",
    66: "Pioggia ghiacciata leggera",
    67: "Pioggia ghiacciata intensa",
    71: "Neve leggera",
    73: "Neve moderata",
    75: "Neve intensa",
    77: "Granelli di neve",
    80: "Rovesci leggeri",
    81: "Rovesci moderati",
    82: "Rovesci violenti",
    85: "Nevicate leggere",
    86: "Nevicate intense",
    95: "Temporale",
    96: "Temporale con grandine leggera",
    99: "Temporale con grandine intensa",
}

WEATHER_EMOJIS = {
    "Cielo sereno": "☀️",
    "Prevalentemente sereno": "🌤️",
    "Parzialmente nuvoloso": "⛅",
    "Nuvoloso": "☁️",
    "Nebbia": "🌫️",
    "Nebbia con brina": "🌫️",
    "Pioggia leggera": "🌦️",
    "Pioggia moderata": "🌧️",
    "Pioggia intensa": "🌧️",
    "Pioggia ghiacciata leggera": "🌨️",
    "Pioggia ghiacciata intensa": "🌨️",
    "Rovesci leggeri": "🌦️",
    "Rovesci moderati": "🌧️",
    "Rovesci violenti": "⛈️",
    "Nevicate leggere": "🌨️",
    "Nevicate intense": "❄️",
    "Temporale": "⛈️",
    "Temporale con grandine leggera": "⛈️",
    "Temporale con grandine intensa": "⛈️",
    "Granelli di neve": "🌨️",
}

def load_cache():
    """Carica la cache dal file JSON."""
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_cache(cache):
    """Salva la cache nel file JSON."""
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=4)
    except IOError:
        pass


def geocode_city(city: str):
    """Converti il nome della città in coordinate geografiche usando Open-Meteo Geocoding."""
    endpoint = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "it", "format": "json"}

    try:
        response = requests.get(endpoint, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        return None, None, f"Errore geocoding Open-Meteo: {exc}"
    except json.JSONDecodeError:
        return None, None, "Risposta geocoding non valida."

    if not data or "results" not in data or not data["results"]:
        return None, None, "La città indicata è scritta in maniera errata o non ci sono informazioni meteo aggiornate"

    first = data["results"][0]
    return first.get("latitude"), first.get("longitude"), None


def get_weather_data(city: str):
    """Ottieni i dati meteo per una città usando Open-Meteo e cache di 1 ora."""
    lat, lon, error = geocode_city(city)
    if error:
        return {"error": error}
    if lat is None or lon is None:
        return {"error": f"Coordinate non trovate per: {city}"}

    city_key = f"{city.strip().lower()}_{lat:.4f}_{lon:.4f}"
    cache = load_cache()
    current_time = time.time()

    if city_key in cache:
        cached_data = cache[city_key]
        if current_time - cached_data.get("timestamp", 0) < 3600:
            return cached_data["data"]

    api_url = (
        "https://api.open-meteo.com/v1/forecast"
        "?current_weather=true"
        "&hourly=relativehumidity_2m,precipitation,windspeed_10m"
        "&daily=temperature_2m_max,temperature_2m_min,weathercode"
        "&forecast_days=5"
        "&timezone=auto"
    )
    params = {"latitude": lat, "longitude": lon}

    try:
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        return {"error": f"Errore servizio meteo: {exc}"}
    except json.JSONDecodeError:
        return {"error": "Risposta meteo non valida."}

    try:
        current = {
            "temperature": data["current_weather"]["temperature"],
            "weather": WEATHER_DESCRIPTIONS.get(data["current_weather"]["weathercode"], "Sconosciuto"),
            "windspeed": data["current_weather"]["windspeed"],
        }
    except (KeyError, TypeError):
        return {"error": "La città indicata è scritta in maniera errata o non ci sono informazioni meteo aggiornate"}

    if "hourly" in data:
        try:
            current["humidity"] = data["hourly"]["relativehumidity_2m"][0]
            current["precipitation"] = data["hourly"]["precipitation"][0]
        except (KeyError, TypeError, IndexError):
            current["humidity"] = "N/A"
            current["precipitation"] = "N/A"

    daily = []
    try:
        for i in range(min(5, len(data["daily"]["time"]))):
            day_forecast = {
                "date": data["daily"]["time"][i],
                "temp_max": data["daily"]["temperature_2m_max"][i],
                "temp_min": data["daily"]["temperature_2m_min"][i],
                "weather": WEATHER_DESCRIPTIONS.get(data["daily"]["weathercode"][i], "Sconosciuto"),
            }
            daily.append(day_forecast)
    except (KeyError, TypeError, IndexError):
        return {"error": "La città indicata è scritta in maniera errata o non ci sono informazioni meteo aggiornate"}

    weather_data = {
        "current": current,
        "forecast": daily,
    }

    cache[city_key] = {"data": weather_data, "timestamp": current_time}
    save_cache(cache)
    return weather_data