"""
Seeds the database with demo restaurants + reviews centered near Chennai,
so the app has data to work with immediately, regardless of API keys.
Run once: python database/seed_data.py
Re-running is safe-ish but will duplicate rows — delete data/smartdine.db to reset.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db import init_db, get_connection, insert_restaurant, insert_review

DEMO_RESTAURANTS = [
    {
        "name": "Annapoorna Family Kitchen", "latitude": 13.0827, "longitude": 80.2707,
        "rating": 4.8, "price_level": 2, "cuisine": "South Indian, Biryani",
        "popular_dishes": "Chicken Biryani, Mutton Chukka, Filter Coffee",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=600",
        "is_open": 1, "has_parking": 1, "address": "Anna Nagar, Chennai",
    },
    {
        "name": "Dosa Point Express", "latitude": 13.0674, "longitude": 80.2376,
        "rating": 4.6, "price_level": 3, "cuisine": "South Indian, Vegetarian",
        "popular_dishes": "Masala Dosa, Idli, Pongal",
        "image_url": "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=600",
        "is_open": 1, "has_parking": 0, "address": "T Nagar, Chennai",
    },
    {
        "name": "Coastal Curry House", "latitude": 13.0500, "longitude": 80.2121,
        "rating": 4.5, "price_level": 2, "cuisine": "Seafood, Meals",
        "popular_dishes": "Fish Curry Meals, Prawn Fry, Rasam",
        "image_url": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600",
        "is_open": 0, "has_parking": 1, "address": "Adyar, Chennai",
    },
    {
        "name": "The Rooftop Grill", "latitude": 13.0358, "longitude": 80.2297,
        "rating": 4.3, "price_level": 3, "cuisine": "Continental, Romantic Dining",
        "popular_dishes": "Grilled Chicken, Pasta, Mocktails",
        "image_url": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600",
        "is_open": 1, "has_parking": 1, "address": "Nungambakkam, Chennai",
    },
    {
        "name": "Green Leaf Vegetarian", "latitude": 13.0904, "longitude": 80.2181,
        "rating": 4.7, "price_level": 1, "cuisine": "Pure Vegetarian",
        "popular_dishes": "Thali, Paneer Butter Masala, Gulab Jamun",
        "image_url": "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600",
        "is_open": 1, "has_parking": 0, "address": "Kilpauk, Chennai",
    },
]

DEMO_REVIEWS = {
    "Annapoorna Family Kitchen": [
        "Great biryani, generous portions, perfect for family dinners.",
        "Weekend waiting time is long but food quality makes up for it.",
        "Service was fast on a weekday visit, staff were friendly.",
        "Best biryani in the area for the price, highly recommend.",
    ],
    "Dosa Point Express": [
        "Crispy dosas and excellent filter coffee, a bit pricey though.",
        "Clean place, quick service, good for a quiet breakfast.",
        "Ambience is nice but seating is limited during peak hours.",
    ],
    "Coastal Curry House": [
        "Fresh seafood, authentic coastal flavors, closes earlier than expected.",
        "Good for lunch meals, portions are generous and tasty.",
    ],
    "The Rooftop Grill": [
        "Lovely ambience for a date night, slightly expensive.",
        "Great view and cocktails, food is good but not exceptional.",
        "Perfect romantic dinner spot, book a table in advance.",
    ],
    "Green Leaf Vegetarian": [
        "Affordable, tasty, unlimited thali is great value.",
        "Best vegetarian option nearby, food quality is consistently good.",
        "Simple decor but the food quality more than makes up for it.",
    ],
}


def run():
    init_db()
    with get_connection() as conn:
        for r in DEMO_RESTAURANTS:
            rid = insert_restaurant(conn, r)
            for review in DEMO_REVIEWS.get(r["name"], []):
                insert_review(conn, rid, review)
    print(f"Seeded {len(DEMO_RESTAURANTS)} restaurants with reviews.")


if __name__ == "__main__":
    run()
