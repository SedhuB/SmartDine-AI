"""
Location services: reverse geocoding (coordinates → address) and forward
geocoding (place name/address → coordinates), both via Google Geocoding API.
"""
import sys
from pathlib import Path
import requests

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import GOOGLE_MAPS_API_KEY

GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"


def reverse_geocode(lat: float, lon: float) -> str:
    """Coordinates -> readable address."""
    if not GOOGLE_MAPS_API_KEY:
        return f"{lat:.4f}, {lon:.4f} (set GOOGLE_MAPS_API_KEY for address lookup)"
    try:
        params = {"latlng": f"{lat},{lon}", "key": GOOGLE_MAPS_API_KEY}
        resp = requests.get(GEOCODE_URL, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "OK" or not data.get("results"):
            return f"{lat:.4f}, {lon:.4f}"
        return data["results"][0].get("formatted_address", f"{lat:.4f}, {lon:.4f}")
    except Exception as e:
        print(f"[location_service] reverse_geocode failed: {e}")
        return f"{lat:.4f}, {lon:.4f}"


def forward_geocode(place_name: str) -> dict | None:
    """
    Place name / address -> coordinates + formatted address.
    e.g. "Sirumugai, Mettupalayam" -> {"latitude": ..., "longitude": ..., "label": "..."}
    Returns None if nothing matches or the key is missing.
    """
    if not GOOGLE_MAPS_API_KEY or not place_name.strip():
        return None
    try:
        params = {"address": place_name, "key": GOOGLE_MAPS_API_KEY, "region": "in"}
        resp = requests.get(GEOCODE_URL, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "OK" or not data.get("results"):
            return None
        result = data["results"][0]
        loc = result["geometry"]["location"]
        return {
            "latitude": loc["lat"],
            "longitude": loc["lng"],
            "label": result.get("formatted_address", place_name),
        }
    except Exception as e:
        print(f"[location_service] forward_geocode failed: {e}")
        return None


def get_default_location() -> dict:
    return {"latitude": 13.0827, "longitude": 80.2707, "label": "Chennai, Tamil Nadu (default — location not shared)"}