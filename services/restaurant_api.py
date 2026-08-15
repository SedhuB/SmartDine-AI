"""
Restaurant data source — Google Places API (New).
Uses Nearby Search for general "what's around me" browsing, and Text
Search for specific cravings (biryani, dosa, etc.) since Text Search
actually understands food-type queries, unlike Nearby Search + keyword
filtering after the fact.
"""
import sys
from pathlib import Path
import requests

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import GOOGLE_MAPS_API_KEY, DEFAULT_SEARCH_RADIUS_M, MAX_SEARCH_RADIUS_M, RADIUS_STEP_M, TOP_N_RECOMMENDATIONS
from database.db import get_all_restaurants
from utils.helpers import haversine_km
from utils.image_handler import resolve_image, build_places_photo_url

NEARBY_SEARCH_URL = "https://places.googleapis.com/v1/places:searchNearby"
TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
MIN_DESIRED_RESULTS = TOP_N_RECOMMENDATIONS * 2

FIELD_MASK = (
    "places.id,places.displayName,places.location,places.rating,"
    "places.priceLevel,places.types,places.currentOpeningHours,"
    "places.formattedAddress,places.photos,places.parkingOptions"
)


def get_nearby_restaurants(
    lat: float, lon: float, max_distance_km: float,
    keyword: str = None, radius_m: int = None,
) -> list[dict]:
    """
    Returns restaurants within `max_distance_km` of (lat, lon).
    If `keyword` is given (e.g. "biryani", "dosa"), uses Places Text Search
    for genuinely relevant results. Otherwise uses Nearby Search for
    general browsing.
    """
    radius = radius_m or DEFAULT_SEARCH_RADIUS_M
    results = []

    if GOOGLE_MAPS_API_KEY:
        while radius <= MAX_SEARCH_RADIUS_M:
            try:
                if keyword:
                    results = _fetch_from_text_search(lat, lon, radius, keyword)
                else:
                    results = _fetch_from_nearby_search(lat, lon, radius)
            except Exception as e:
                print(f"[restaurant_api] Places API failed: {e}")
                results = []
                break
            if len(results) >= MIN_DESIRED_RESULTS:
                break
            radius += RADIUS_STEP_M

    # Supplement with seeded DB restaurants genuinely within range
    for r in get_all_restaurants():
        dist = haversine_km(lat, lon, r["latitude"], r["longitude"])
        if keyword and keyword.lower() not in f"{r.get('cuisine','')} {r.get('name','')}".lower():
            continue
        r = dict(r)
        r["distance_km"] = round(dist, 1)
        r["image_url"] = resolve_image(r)
        results.append(r)

    seen = set()
    deduped = []
    for r in results:
        key = r["name"].strip().lower()
        if key not in seen:
            seen.add(key)
            deduped.append(r)

    in_range = [r for r in deduped if r.get("distance_km", 999) <= max_distance_km]
    in_range.sort(key=lambda x: x["distance_km"])
    return in_range


def get_nearest_restaurant_distance(lat: float, lon: float) -> float | None:
    results = []
    if GOOGLE_MAPS_API_KEY:
        try:
            results = _fetch_from_nearby_search(lat, lon, MAX_SEARCH_RADIUS_M)
        except Exception:
            results = []
    for r in get_all_restaurants():
        dist = haversine_km(lat, lon, r["latitude"], r["longitude"])
        results.append({"distance_km": dist})
    if not results:
        return None
    return round(min(r["distance_km"] for r in results), 1)


def _fetch_from_nearby_search(lat: float, lon: float, radius_m: int) -> list[dict]:
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
        "X-Goog-FieldMask": FIELD_MASK,
    }
    payload = {
        "includedTypes": ["restaurant"],
        "maxResultCount": 20,
        "locationRestriction": {
            "circle": {"center": {"latitude": lat, "longitude": lon}, "radius": float(radius_m)}
        },
    }
    resp = requests.post(NEARBY_SEARCH_URL, headers=headers, json=payload, timeout=15)
    resp.raise_for_status()
    return _parse_places(resp.json().get("places", []), lat, lon)


def _fetch_from_text_search(lat: float, lon: float, radius_m: int, keyword: str) -> list[dict]:
    """
    Text Search understands food-type queries properly — searching
    "biryani restaurant" actually returns biryani places, unlike Nearby
    Search which just returns all restaurants regardless of cuisine.
    """
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
        "X-Goog-FieldMask": FIELD_MASK,
    }
    payload = {
        "textQuery": f"{keyword} restaurant",
        "maxResultCount": 20,
        "locationBias": {
            "circle": {"center": {"latitude": lat, "longitude": lon}, "radius": float(radius_m)}
        },
    }
    resp = requests.post(TEXT_SEARCH_URL, headers=headers, json=payload, timeout=15)
    resp.raise_for_status()
    return _parse_places(resp.json().get("places", []), lat, lon)


def _parse_places(places: list, lat: float, lon: float) -> list[dict]:
    restaurants = []
    for place in places:
        name = place.get("displayName", {}).get("text")
        loc = place.get("location", {})
        p_lat, p_lon = loc.get("latitude"), loc.get("longitude")
        if not name or p_lat is None or p_lon is None:
            continue

        photo_url = ""
        photos = place.get("photos", [])
        if photos:
            photo_url = build_places_photo_url(photos[0].get("name", ""))

        opening = place.get("currentOpeningHours", {})
        is_open = opening.get("openNow", True)

        price_map = {
            "PRICE_LEVEL_FREE": 1, "PRICE_LEVEL_INEXPENSIVE": 1,
            "PRICE_LEVEL_MODERATE": 2, "PRICE_LEVEL_EXPENSIVE": 3,
            "PRICE_LEVEL_VERY_EXPENSIVE": 3,
        }
        price_level = price_map.get(place.get("priceLevel", ""), 2)

        cuisine_types = [t.replace("_", " ").title() for t in place.get("types", [])
                          if t not in ("restaurant", "food", "point_of_interest", "establishment")]

        restaurant = {
            "id": place.get("id"),
            "name": name,
            "latitude": p_lat,
            "longitude": p_lon,
            "rating": place.get("rating", 0) or 0,
            "price_level": price_level,
            "cuisine": ", ".join(cuisine_types[:2]) if cuisine_types else "Restaurant",
            "popular_dishes": "",
            "is_open": int(bool(is_open)),
            "has_parking": 1 if place.get("parkingOptions") else 0,
            "address": place.get("formattedAddress", "Address not listed"),
            "distance_km": round(haversine_km(lat, lon, p_lat, p_lon), 1),
            "image_url": photo_url,
        }
        if not restaurant["image_url"]:
            restaurant["image_url"] = resolve_image(restaurant)
        restaurants.append(restaurant)

    restaurants.sort(key=lambda x: x["distance_km"])
    return restaurants