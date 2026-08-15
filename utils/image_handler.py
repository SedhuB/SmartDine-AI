"""
Resolves a display image for each restaurant — real Google Places photo
when available, otherwise a stable placeholder.
"""
import hashlib
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import GOOGLE_MAPS_API_KEY

PLACES_PHOTO_URL = "https://places.googleapis.com/v1/{photo_name}/media"


def build_places_photo_url(photo_name: str, max_width: int = 600) -> str:
    """
    photo_name comes from a Places API response's photos[].name field,
    e.g. 'places/ChIJ.../photos/AWU5...'
    """
    if not photo_name or not GOOGLE_MAPS_API_KEY:
        return ""
    return f"https://places.googleapis.com/v1/{photo_name}/media?maxWidthPx={max_width}&key={GOOGLE_MAPS_API_KEY}"


def get_placeholder_image_url(restaurant_name: str, width: int = 600, height: int = 400) -> str:
    seed = hashlib.md5(restaurant_name.encode()).hexdigest()[:10]
    return f"https://picsum.photos/seed/{seed}/{width}/{height}"


def resolve_image(restaurant: dict) -> str:
    """Use a real Places photo if present, otherwise fall back to a placeholder."""
    if restaurant.get("image_url"):
        return restaurant["image_url"]
    return get_placeholder_image_url(restaurant.get("name", "restaurant"))