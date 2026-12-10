import logging
import math
from typing import Any, Dict, List, Optional, Tuple
import httpx

from app.config import settings

logger = logging.getLogger(__name__)

# Verified coordinates for major starting cities in Karnataka / India
KNOWN_CITY_COORDS: Dict[str, Tuple[float, float]] = {
    "bengaluru": (12.9716, 77.5946),
    "bangalore": (12.9716, 77.5946),
    "mysuru": (12.2958, 76.6394),
    "mysore": (12.2958, 76.6394),
    "mangaluru": (12.9141, 74.8560),
    "mangalore": (12.9141, 74.8560),
    "hubballi": (15.3647, 75.1240),
    "hubli": (15.3647, 75.1240),
    "dharwad": (15.4589, 75.0078),
    "belagavi": (15.8497, 74.4977),
    "belgaum": (15.8497, 74.4977),
    "shivamogga": (13.9299, 75.5681),
    "shimoga": (13.9299, 75.5681),
    "hassan": (13.0033, 76.1004),
    "tumakuru": (13.3379, 77.1173),
    "kalaburagi": (17.3297, 76.8343),
    "ballari": (15.1394, 76.9214),
    "udupi": (13.3409, 74.7421),
    "chikkamagaluru": (13.3161, 75.7720),
    "coorg": (12.4244, 75.7382),
    "madikeri": (12.4244, 75.7382),
    "hampi": (15.3350, 76.4600),
    "hospet": (15.2689, 76.3909),
    "gokarna": (14.5479, 74.3188),
    "badami": (15.9150, 75.6768),
    "jog falls": (14.2294, 74.8124),
    "dandeli": (15.2667, 74.6167),
    "murudeshwar": (14.0940, 74.4845),
    "goa": (15.2993, 74.1240),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
    "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567),
    "kochi": (9.9312, 76.2673),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def resolve_city_coords(city_name: str) -> Optional[Tuple[float, float]]:
    key = city_name.strip().lower()
    for k, coords in KNOWN_CITY_COORDS.items():
        if k in key or key in k:
            return coords
    return None


async def compute_route(waypoints: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute route distance, duration, and geometry across waypoints [{name, lat, lng}].
    Priority:
      1. Google Maps Routes API (when GOOGLE_MAPS_API_KEY is configured)
      2. OSRM public road routing API
      3. Honest Haversine road-factor estimate (1.28x straight-line distance)
    """
    valid = [w for w in waypoints if w.get("lat") is not None and w.get("lng") is not None]
    if len(valid) < 2:
        return {
            "provider": "none",
            "distance_km": 0.0,
            "duration_minutes": 0,
            "legs": [],
            "geometry": [[w["lat"], w["lng"]] for w in valid],
            "note": "At least two waypoints with coordinates are required.",
        }

    # 1. Google Maps Routes API if configured
    if settings.google_maps_api_key:
        try:
            origin = valid[0]
            dest = valid[-1]
            intermediates = [
                {"location": {"latLng": {"latitude": w["lat"], "longitude": w["lng"]}}}
                for w in valid[1:-1]
            ]
            body: Dict[str, Any] = {
                "origin": {"location": {"latLng": {"latitude": origin["lat"], "longitude": origin["lng"]}}},
                "destination": {"location": {"latLng": {"latitude": dest["lat"], "longitude": dest["lng"]}}},
                "travelMode": "DRIVE",
            }
            if intermediates:
                body["intermediates"] = intermediates
            headers = {
                "X-Goog-Api-Key": settings.google_maps_api_key,
                "X-Goog-FieldMask": "routes.duration,routes.distanceMeters,routes.legs.distanceMeters,routes.legs.duration",
            }
            async with httpx.AsyncClient(timeout=8.0) as client:
                r = await client.post(
                    "https://routes.googleapis.com/directions/v2:computeRoutes",
                    json=body,
                    headers=headers,
                )
                r.raise_for_status()
                data = r.json()
                route = data["routes"][0]
                dist_km = round(route["distanceMeters"] / 1000.0, 1)
                dur_sec = int(route["duration"].rstrip("s"))
                legs = []
                for idx, leg in enumerate(route.get("legs", [])):
                    legs.append(
                        {
                            "from": valid[idx]["name"],
                            "to": valid[idx + 1]["name"],
                            "distance_km": round(leg.get("distanceMeters", 0) / 1000.0, 1),
                            "duration_minutes": round(int(leg.get("duration", "0s").rstrip("s")) / 60),
                        }
                    )
                return {
                    "provider": "Google Maps Routes API",
                    "distance_km": dist_km,
                    "duration_minutes": round(dur_sec / 60),
                    "legs": legs,
                    "geometry": [[w["lat"], w["lng"]] for w in valid],
                    "note": "Live driving route via Google Maps Routes API.",
                }
        except Exception as exc:
            logger.warning("Google Routes API failed, falling back to OSRM/estimate: %s", exc)

    # 2. OSRM public road routing
    try:
        coords_str = ";".join(f"{w['lng']},{w['lat']}" for w in valid)
        osrm_url = f"https://router.project-osrm.org/route/v1/driving/{coords_str}"
        async with httpx.AsyncClient(timeout=6.0) as client:
            r = await client.get(osrm_url, params={"overview": "full", "geometries": "geojson"})
            r.raise_for_status()
            data = r.json()
            if data.get("code") == "Ok" and data.get("routes"):
                route = data["routes"][0]
                dist_km = round(route["distance"] / 1000.0, 1)
                dur_min = round(route["duration"] / 60.0)
                geom_lnglat = route["geometry"]["coordinates"]
                geom_latlng = [[pt[1], pt[0]] for pt in geom_lnglat]
                legs = []
                for idx, leg in enumerate(route.get("legs", [])):
                    legs.append(
                        {
                            "from": valid[idx]["name"],
                            "to": valid[idx + 1]["name"],
                            "distance_km": round(leg["distance"] / 1000.0, 1),
                            "duration_minutes": round(leg["duration"] / 60.0),
                        }
                    )
                return {
                    "provider": "OpenStreetMap OSRM Road Routing",
                    "distance_km": dist_km,
                    "duration_minutes": dur_min,
                    "legs": legs,
                    "geometry": geom_latlng,
                    "note": "Real road distance and travel time via OpenStreetMap OSRM.",
                }
    except Exception as exc:
        logger.info("OSRM unavailable, using Haversine road-factor calculation: %s", exc)

    # 3. Transparent Haversine estimate (1.28x road winding factor in Western Ghats/Karnataka)
    total_km = 0.0
    legs = []
    for idx in range(len(valid) - 1):
        a, b = valid[idx], valid[idx + 1]
        leg_km = round(haversine_km(a["lat"], a["lng"], b["lat"], b["lng"]) * 1.28, 1)
        leg_min = max(15, round((leg_km / 48.0) * 60))
        total_km += leg_km
        legs.append(
            {
                "from": a["name"],
                "to": b["name"],
                "distance_km": leg_km,
                "duration_minutes": leg_min,
            }
        )
    return {
        "provider": "Haversine Road-Factor Estimate",
        "distance_km": round(total_km, 1),
        "duration_minutes": sum(l["duration_minutes"] for l in legs),
        "legs": legs,
        "geometry": [[w["lat"], w["lng"]] for w in valid],
        "note": "Estimated road distance calculated from verified geographic coordinates (48 km/h avg hill/highway speed).",
    }
