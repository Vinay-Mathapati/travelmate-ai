import logging
from typing import Any, Dict, List
import httpx

logger = logging.getLogger(__name__)

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy / Misty",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
}


def describe_wmo(code: int) -> str:
    return WMO_CODES.get(code, "Variable conditions")


def build_weather_advisory(current: Dict[str, Any], daily: List[Dict[str, Any]]) -> str:
    if not current and not daily:
        return "Live weather data unavailable; check local forecast before outdoor treks."
    rain_probs = [d.get("precipitation_probability_max", 0) or 0 for d in daily[:3]]
    max_rain = max(rain_probs) if rain_probs else 0
    temp = current.get("temperature_c")

    if max_rain >= 60:
        return (
            "High rain probability forecast. Schedule outdoor treks and waterfalls earlier in the day, "
            "carry waterproof gear, and avoid slippery cliff trails during heavy downpours."
        )
    if temp is not None and temp >= 34:
        return (
            "Warm daytime temperatures expected. Plan outdoor heritage sightseeing between 6:30 AM and 10:30 AM "
            "or after 4:00 PM, and carry hydration."
        )
    if temp is not None and temp <= 17:
        return "Cool hill-station weather expected. Carry light woollens for early morning viewpoints."
    return "Pleasant travel conditions forecast for outdoor sightseeing and road travel."


async def fetch_open_meteo_weather(lat: float, lng: float, destination_name: str = "") -> Dict[str, Any]:
    """Fetch live weather and 7-day forecast from Open-Meteo API. Never fabricates data on failure."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        curr_raw = data.get("current", {})
        current = {
            "temperature_c": curr_raw.get("temperature_2m"),
            "apparent_temperature_c": curr_raw.get("apparent_temperature"),
            "humidity_percent": curr_raw.get("relative_humidity_2m"),
            "wind_speed_kmh": curr_raw.get("wind_speed_10m"),
            "weather_code": curr_raw.get("weather_code"),
            "condition": describe_wmo(curr_raw.get("weather_code", -1)),
        }

        daily_raw = data.get("daily", {})
        dates = daily_raw.get("time", [])
        codes = daily_raw.get("weather_code", [])
        tmax = daily_raw.get("temperature_2m_max", [])
        tmin = daily_raw.get("temperature_2m_min", [])
        precip = daily_raw.get("precipitation_probability_max", [])

        daily = []
        for idx, dt in enumerate(dates):
            code = codes[idx] if idx < len(codes) else -1
            daily.append(
                {
                    "date": dt,
                    "condition": describe_wmo(code),
                    "temp_max_c": tmax[idx] if idx < len(tmax) else None,
                    "temp_min_c": tmin[idx] if idx < len(tmin) else None,
                    "precipitation_probability_max": precip[idx] if idx < len(precip) else 0,
                }
            )

        return {
            "status": "live",
            "provider": "Open-Meteo API",
            "destination": destination_name,
            "latitude": lat,
            "longitude": lng,
            "current": current,
            "daily": daily,
            "advisory": build_weather_advisory(current, daily),
        }
    except Exception as exc:
        logger.warning("Open-Meteo request failed for %s: %s", destination_name, exc)
        return {
            "status": "unavailable",
            "provider": "Open-Meteo API",
            "destination": destination_name,
            "latitude": lat,
            "longitude": lng,
            "current": None,
            "daily": [],
            "advisory": "Live Open-Meteo weather service is currently unreachable; no weather values were invented.",
            "error": str(exc),
        }
