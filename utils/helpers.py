"""Small, dependency-light utility functions used across the app."""
from math import radians, sin, cos, sqrt, atan2


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


def price_symbol(level: int) -> str:
    return "₹" * max(1, min(level, 4))


PRICE_LABELS = {1: "Budget (under ₹300 for two)", 2: "Mid-range (₹300–700 for two)", 3: "Premium (₹700+ for two)"}

# Rough per-person cost estimate by price level, used for group budget calculation
PER_PERSON_COST = {1: 150, 2: 350, 3: 700}


def price_label(level: int) -> str:
    level = max(1, min(int(level or 2), 3))
    return f"{price_symbol(level)} — {PRICE_LABELS[level]}"


def estimate_group_cost(price_level: int, group_size: int) -> dict:
    """
    Estimates total cost for a group, based on price_level. Returns a
    low-high range since actual spend varies by order choices.
    """
    level = max(1, min(int(price_level or 2), 3))
    per_person = PER_PERSON_COST[level]
    low = int(per_person * 0.8 * group_size)
    high = int(per_person * 1.3 * group_size)
    return {"per_person": per_person, "low": low, "high": high, "group_size": group_size}


def get_directions_url(origin_lat: float, origin_lon: float, dest_lat: float, dest_lon: float) -> str:
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={origin_lat},{origin_lon}"
        f"&destination={dest_lat},{dest_lon}"
        "&travelmode=driving"
    )


def get_start_navigation_url(origin_lat: float, origin_lon: float, dest_lat: float, dest_lon: float) -> str:
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={origin_lat},{origin_lon}"
        f"&destination={dest_lat},{dest_lon}"
        "&travelmode=driving"
        "&dir_action=navigate"
    )