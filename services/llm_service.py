"""
All calls to the Gemini LLM live here, isolated from the rest of the app.
"""
import sys
import json
from pathlib import Path
from google import genai
from google.genai import types

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import GOOGLE_API_KEY, GEMINI_MODEL

_client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None


def _call(prompt: str, system: str = "", max_tokens: int = 500) -> str:
    if _client is None:
        raise RuntimeError("GOOGLE_API_KEY is not set. Add it to your .env file.")

    response = _client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system if system else None,
            max_output_tokens=max_tokens,
        ),
    )
    return response.text.strip()


def parse_query(user_query: str) -> dict:
    if not user_query:
        return {"cuisine_keywords": [], "max_price_level": None, "must_be_open": False,
                "requires_parking": False, "vibe": None, "dish_keywords": []}
    system = (
        "You extract structured search filters from a restaurant search query. "
        "Respond ONLY with valid JSON, no preamble, no markdown fences, no explanation. "
        "Schema: {\"cuisine_keywords\": [string], \"max_price_level\": int or null "
        "(1=budget,2=mid,3=expensive), \"must_be_open\": bool, "
        "\"requires_parking\": bool, \"vibe\": string or null, \"dish_keywords\": [string]}"
    )
    raw = _call(user_query, system=system, max_tokens=300)
    cleaned = raw.strip().strip("`")
    if cleaned.startswith("json"):
        cleaned = cleaned[4:].strip()
    try:
        return json.loads(cleaned)
    except Exception:
        return {"cuisine_keywords": [], "max_price_level": None, "must_be_open": False,
                "requires_parking": False, "vibe": None, "dish_keywords": []}


def summarize_reviews(restaurant_name: str, reviews: list[str]) -> str:
    if not reviews:
        return "No written reviews available yet."
    system = (
        "Summarize these customer reviews in 2-3 sentences. Be balanced: "
        "mention both what customers like and any recurring complaints."
    )
    prompt = f"Restaurant: {restaurant_name}\n\nReviews:\n" + "\n".join(f"- {r}" for r in reviews)
    return _call(prompt, system=system, max_tokens=200)


def explain_recommendation(restaurant: dict, rank: int, user_query: str, peers: list[dict] = None) -> str:
    system = (
        "You are explaining why a restaurant was recommended, in 1-2 warm, "
        "specific sentences. Reference concrete facts given to you (distance, "
        "rating, price) and, if peer restaurants are listed, briefly note how "
        "this one compares to them. Do not invent details."
    )
    peer_lines = ""
    if peers:
        peer_lines = "\n\nOther recommended options for comparison:\n" + "\n".join(
            f"- {p['name']}: rating {p.get('rating')}, {p.get('distance_km')} km, price level {p.get('price_level')}"
            for p in peers
        )

    prompt = (
        f"User asked: \"{user_query}\"\n"
        f"Rank: #{rank}\n"
        f"Restaurant: {restaurant['name']}\n"
        f"Rating: {restaurant.get('rating')}\n"
        f"Distance: {restaurant.get('distance_km')} km\n"
        f"Price level: {restaurant.get('price_level')}\n"
        f"Open now: {bool(restaurant.get('is_open'))}"
        f"{peer_lines}"
    )
    return _call(prompt, system=system, max_tokens=180)


def explain_why_not(top_choice: dict, other: dict, user_query: str) -> str:
    system = (
        "Explain, in 2-3 short bullet points, why this restaurant ranked "
        "lower than the top choice for this user's request. Be specific and "
        "factual, comparing the numbers given. Keep it constructive, not negative."
    )
    prompt = (
        f"User asked: \"{user_query}\"\n\n"
        f"Top choice: {top_choice['name']} — rating {top_choice.get('rating')}, "
        f"{top_choice.get('distance_km')} km, price level {top_choice.get('price_level')}\n\n"
        f"This restaurant: {other['name']} — rating {other.get('rating')}, "
        f"{other.get('distance_km')} km, price level {other.get('price_level')}"
    )
    return _call(prompt, system=system, max_tokens=200)