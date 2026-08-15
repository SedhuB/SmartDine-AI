"""
SmartDine AI — Streamlit entry point.
"""
import time
import streamlit as st
from streamlit_js_eval import get_geolocation

from database.db import init_db, restaurant_count
from database.seed_data import run as seed_demo_data
from services.location_service import reverse_geocode, forward_geocode
from services.restaurant_api import get_nearest_restaurant_distance
from services.rag_service import build_index
from agent.langgraph_agent import run_agent
from components.ui_components import render_recommendation_card, render_comparison_table, render_location_banner
from utils.cuisine_data import CUISINE_CATEGORIES
from utils.theme import CUSTOM_CSS

st.set_page_config(page_title="SmartDine AI", page_icon="🍽️", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

init_db()
if restaurant_count() == 0:
    seed_demo_data()
if "rag_index_built" not in st.session_state:
    build_index()
    st.session_state["rag_index_built"] = True
if "search_history" not in st.session_state:
    st.session_state["search_history"] = []

st.title("🍽️ SmartDine AI")
st.caption("Intelligent Restaurant Discovery & Recommendation System — LLM · RAG · Agentic AI")

# --- Sidebar: recent searches -----------------------------------------
with st.sidebar:
    st.markdown("### 🕘 Recent Searches")
    if st.session_state["search_history"]:
        for i, past_query in enumerate(reversed(st.session_state["search_history"])):
            if st.button(f"🔁 {past_query}", key=f"history_{i}", use_container_width=True):
                st.session_state["query"] = past_query
                st.session_state["rerun_from_history"] = True
                st.rerun()
        if st.button("🗑️ Clear history", use_container_width=True):
            st.session_state["search_history"] = []
            st.rerun()
    else:
        st.caption("Your last 5 searches will appear here.")

# --- Location ---------------------------------------------------------
if "location" not in st.session_state:
    st.markdown("### 📍 First, let's find you")
    st.write("Click below and allow location access in your browser's popup.")

    if st.button("📍 Detect my current location", type="primary"):
        st.session_state["awaiting_location"] = True
        st.session_state["location_check_count"] = 0
        st.rerun()

    if st.session_state.get("awaiting_location"):
        with st.spinner("Detecting your location... allow the browser popup if it appears"):
            loc = get_geolocation()

        if loc and "coords" in loc:
            lat, lon = loc["coords"]["latitude"], loc["coords"]["longitude"]
            with st.spinner("Finding your address..."):
                label = reverse_geocode(lat, lon)
            st.session_state["location"] = {"latitude": lat, "longitude": lon, "label": label}
            st.session_state["awaiting_location"] = False
            st.rerun()
        else:
            st.session_state["location_check_count"] = st.session_state.get("location_check_count", 0) + 1
            if st.session_state["location_check_count"] < 15:
                time.sleep(0.5)
                st.rerun()
            else:
                st.error(
                    "Couldn't detect location automatically — laptops often report "
                    "inaccurate location since they lack GPS. Type your place name below instead."
                )
                st.session_state["awaiting_location"] = False

    st.divider()
    st.markdown("#### ✍️ Or just type where you are")
    st.caption("Know your area/town/village name? Type it below — no coordinates needed.")
    place_input = st.text_input(
        "Your location",
        placeholder="e.g. Sirumugai, Mettupalayam, Coimbatore",
        label_visibility="collapsed",
    )
    if st.button("🔍 Find this place"):
        if place_input.strip():
            with st.spinner("Looking up this place..."):
                found = forward_geocode(place_input)
            if found:
                st.session_state["location"] = found
                st.rerun()
            else:
                st.error("Couldn't find that place. Try adding your district/state, e.g. 'Sirumugai, Coimbatore, Tamil Nadu'.")
        else:
            st.warning("Type a place name first.")

    st.stop()

location = st.session_state["location"]
render_location_banner(location["label"])

with st.expander("📍 Location options"):
    if st.button("🔄 Change my location"):
        for key in ["location", "awaiting_location", "location_check_count"]:
            st.session_state.pop(key, None)
        st.rerun()

st.divider()

# --- Example quick-search chips --------------------------------------------
st.markdown("### 🔎 What are you in the mood for?")
example_queries = [
    "Best biryani under ₹500",
    "Family restaurant near me",
    "Romantic dinner place",
    "Restaurants open now",
    "Best vegetarian restaurant",
]
cols = st.columns(len(example_queries))
for col, example in zip(cols, example_queries):
    if col.button(example, use_container_width=True):
        st.session_state["query"] = example

query = st.text_input(
    "Search",
    value=st.session_state.get("query", ""),
    placeholder="e.g. Family restaurant under ₹1000 that's open now with parking",
    label_visibility="collapsed",
)

# --- Preferences -------------------------------------------------------
st.markdown("### 🎯 Or refine with specific preferences")

st.markdown("**Cuisine / Dishes** — expand a category to pick specific dishes")
pref_cuisine = []
cuisine_cols = st.columns(2)
for idx, (category, dishes) in enumerate(CUISINE_CATEGORIES.items()):
    with cuisine_cols[idx % 2]:
        with st.expander(category):
            selected = st.multiselect(
                f"Pick from {category}",
                dishes,
                key=f"cuisine_{category}",
                label_visibility="collapsed",
            )
            pref_cuisine.extend(selected)

p2, p3 = st.columns(2)
with p2:
    pref_budget = st.select_slider("Max budget", options=["Any", "₹", "₹₹", "₹₹₹"], value="Any")
with p3:
    pref_vibe = st.selectbox(
        "Vibe", ["Any", "Family", "Romantic", "Quick bite", "Casual", "Outdoor seating", "Fine dining", "Budget-friendly"]
    )

p4, p5, p6 = st.columns(3)
with p4:
    pref_open_now = st.checkbox("Must be open now")
with p5:
    pref_parking = st.checkbox("Needs parking")
with p6:
    group_size = st.number_input("👥 Group size", min_value=1, max_value=20, value=2, step=1)

st.markdown("### 📏 Search radius")
max_distance = st.slider("Show restaurants within (km)", min_value=5, max_value=50, value=20, step=5)

search_clicked = st.button("✨ Find restaurants", type="primary")

# --- Run agent -----------------------------------------------------------
if search_clicked:
    price_map = {"Any": None, "₹": 1, "₹₹": 2, "₹₹₹": 3}
    explicit_filters = {
        "cuisine_keywords": pref_cuisine,
        "max_price_level": price_map.get(pref_budget),
        "must_be_open": pref_open_now,
        "requires_parking": pref_parking,
        "vibe": None if pref_vibe == "Any" else pref_vibe,
    }
    effective_query = query.strip() or f"{pref_vibe if pref_vibe != 'Any' else ''} restaurant {' '.join(pref_cuisine)}".strip()

    if not effective_query:
        st.warning("Type a search, or select at least one dish/preference first.")
    else:
        # Save to search history (keep last 5, no duplicates)
        history = st.session_state["search_history"]
        if effective_query in history:
            history.remove(effective_query)
        history.append(effective_query)
        st.session_state["search_history"] = history[-5:]

        with st.spinner("Agent is thinking: searching, filtering, checking hours, reading reviews..."):
            try:
                results = run_agent(
                    effective_query, location["latitude"], location["longitude"],
                    explicit_filters=explicit_filters, max_distance_km=float(max_distance),
                )
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                results = []

        if not results:
            nearest = get_nearest_restaurant_distance(location["latitude"], location["longitude"])
            if nearest is not None:
                st.warning(
                    f"No restaurants found within {max_distance} km. "
                    f"The nearest one we know about is ~{nearest} km away — "
                    "try increasing the search radius slider above."
                )
            else:
                st.warning("No restaurant data found for this area at all.")
        else:
            count = len(results)
            if count >= 3:
                st.markdown("## 🏆 Top 3 AI Recommendations")
            else:
                plural = "s" if count > 1 else ""
                st.markdown(f"## 🏆 {count} Recommendation{plural} Found")
                st.info(
                    f"Only {count} restaurant{plural} matched your filters within "
                    f"{max_distance} km — showing what's available. Try widening the "
                    "radius or relaxing a filter for more options."
                )

            top_choice = results[0]
            for rank, restaurant in enumerate(results, start=1):
                render_recommendation_card(restaurant, rank, top_choice, effective_query, location, group_size=group_size)

            if count > 1:
                st.divider()
                render_comparison_table(results)
else:
    st.info("👆 Detect your location, tap an example, or set preferences, then click Find restaurants.")