"""
Pure UI rendering functions — no business logic.
"""
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utils.helpers import price_symbol, price_label, get_directions_url, get_start_navigation_url, estimate_group_cost
from utils.image_handler import resolve_image
from services.llm_service import explain_why_not

MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}


def render_recommendation_card(restaurant: dict, rank: int, top_choice: dict, user_query: str, user_location: dict, group_size: int = 1):
    with st.container(border=True):
        col1, col2 = st.columns([1, 2])

        with col1:
            st.image(resolve_image(restaurant), use_container_width=True)

        with col2:
            st.markdown(f"### {MEDALS.get(rank, '🍴')} {restaurant['name']}")
            st.markdown(
                f'<span class="distance-badge">📍 {restaurant.get("distance_km", "?")} km away</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f"⭐ **{restaurant.get('rating', 'N/A')}**  |  "
                f"💰 {price_label(restaurant.get('price_level', 2))}  |  "
                f"🕒 {'Open now' if restaurant.get('is_open') else 'Closed'}"
            )
            st.caption(f"📌 {restaurant.get('address', 'Address not listed')} | Cuisine: {restaurant.get('cuisine', 'N/A')}")

            if group_size and group_size > 0:
                budget = estimate_group_cost(restaurant.get("price_level", 2), group_size)
                st.markdown(
                    f"👥 **For {budget['group_size']} {'person' if budget['group_size'] == 1 else 'people'}:** "
                    f"expect ~₹{budget['low']}–₹{budget['high']} total "
                    f"(~₹{budget['per_person']}/person)"
                )

            st.info(f"🤖 **AI Reason:** {restaurant.get('ai_reason', '')}")

            if restaurant.get("review_summary"):
                with st.expander("📝 AI Review Summary"):
                    st.write(restaurant["review_summary"])

            map_col1, map_col2 = st.columns(2)
            with map_col1:
                directions_url = get_directions_url(
                    user_location["latitude"], user_location["longitude"],
                    restaurant["latitude"], restaurant["longitude"],
                )
                st.link_button(f"🗺️ View Route ({restaurant.get('distance_km', '?')} km)", directions_url, use_container_width=True)
            with map_col2:
                nav_url = get_start_navigation_url(
                    user_location["latitude"], user_location["longitude"],
                    restaurant["latitude"], restaurant["longitude"],
                )
                st.link_button("🧭 Start Navigation", nav_url, use_container_width=True, type="primary")

            if rank != 1:
                with st.expander("❓ Why not #1?"):
                    if st.button("Explain", key=f"whynot_{restaurant.get('id', rank)}_{restaurant['name']}"):
                        try:
                            explanation = explain_why_not(top_choice, restaurant, user_query)
                        except RuntimeError:
                            explanation = "Set your LLM API key in .env to enable this explanation."
                        st.write(explanation)


def render_comparison_table(restaurants: list[dict]):
    if not restaurants:
        return
    st.markdown("### 📊 Compare Recommendations")

    rows = {
        "Rating": [f"⭐ {r.get('rating', 'N/A')}" for r in restaurants],
        "Distance": [f"{r.get('distance_km', '?')} km" for r in restaurants],
        "Price": [price_label(r.get("price_level", 2)) for r in restaurants],
        "Open Now": ["Yes" if r.get("is_open") else "No" for r in restaurants],
        "Cuisine": [r.get("cuisine", "-") for r in restaurants],
    }
    import pandas as pd
    df = pd.DataFrame(rows, index=[r["name"] for r in restaurants]).T
    st.dataframe(df, use_container_width=True)


def render_location_banner(label: str):
    st.caption(f"📍 Your location: **{label}**")