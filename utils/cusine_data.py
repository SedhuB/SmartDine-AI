"""
Categorized Indian food data, weighted toward Tamil Nadu cuisine, used to
populate the preference filters and to help the LLM/search understand
dish-level queries better.
"""

CUISINE_CATEGORIES = {
    "🍗 Non-Vegetarian": [
        "Chicken Biryani", "Mutton Biryani", "Chicken 65", "Chicken Chettinad",
        "Mutton Chukka", "Kola Urundai", "Chicken Kothu Parotta", "Nattu Kozhi Curry",
        "Mutton Sukka", "Chicken Curry", "Egg Kothu Parotta", "Chicken Manchurian",
        "Pepper Chicken", "Mutton Kuzhambu", "Chicken Tikka",
    ],
    "🐟 Seafood": [
        "Fish Curry Meals", "Meen Kuzhambu", "Prawn Fry", "Fish Fry",
        "Crab Masala", "Squid Fry", "Fish Biryani", "Nethili Fry",
    ],
    "🥗 Vegetarian": [
        "Sambar Rice", "Rasam Rice", "Curd Rice", "Vegetable Kurma",
        "Paneer Butter Masala", "Vegetable Biryani", "Poriyal", "Kootu",
        "Avial", "Chana Masala", "Dal Tadka", "Paneer Tikka",
    ],
    "🌱 Vegan / Jain / Pure Veg": [
        "Jain Thali", "Vegan Thali", "No-Onion No-Garlic Meals",
        "Steamed Idli", "Plain Dosa", "Vegetable Salad", "Boiled Sprouts",
    ],
    "🍚 Tamil Nadu Tiffin / Breakfast": [
        "Idli", "Dosa", "Masala Dosa", "Uthappam", "Pongal", "Idiyappam",
        "Appam", "Rava Kesari", "Vada", "Medu Vada", "Rava Dosa",
        "Set Dosa", "Puttu",
    ],
    "🍛 South Indian Meals": [
        "Sambar", "Rasam", "Meals (Full Thali)", "Kootu Curry", "Vatha Kuzhambu",
        "Puliyodarai", "Curd Rice", "Lemon Rice", "Tamarind Rice",
    ],
    "🥘 Street Food": [
        "Kothu Parotta", "Parotta with Salna", "Bajji", "Bonda", "Vada Pav",
        "Pani Puri", "Chaat", "Sundal", "Corn Chaat", "Masala Puri",
    ],
    "🍜 Chinese / Indo-Chinese": [
        "Gobi Manchurian", "Veg Noodles", "Chicken Noodles", "Fried Rice",
        "Chilli Chicken", "Veg Manchurian", "Schezwan Rice",
    ],
    "🍰 Desserts": [
        "Payasam", "Gulab Jamun", "Jangiri", "Mysore Pak", "Halwa",
        "Rava Kesari", "Ice Cream", "Kulfi", "Rasgulla", "Kaju Katli",
    ],
    "☕ Beverages / Cafe": [
        "Filter Coffee", "Masala Chai", "Tender Coconut", "Fresh Juice",
        "Lassi", "Buttermilk (Chaas)", "Badam Milk", "Rose Milk",
    ],
}


def get_all_dishes_flat() -> list[str]:
    """Flat list of every dish across all categories — used for LLM prompt hints."""
    all_dishes = []
    for dishes in CUISINE_CATEGORIES.values():
        all_dishes.extend(dishes)
    return all_dishes


def get_category_names() -> list[str]:
    return list(CUISINE_CATEGORIES.keys())