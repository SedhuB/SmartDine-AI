"""
Feature 8: Agentic AI — LangGraph pipeline chaining location -> search ->
filter -> retrieve reviews -> rank -> explain -> Top 3.
"""
import sys
from pathlib import Path
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, END

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import TOP_N_RECOMMENDATIONS
from services.restaurant_api import get_nearby_restaurants
from services.rag_service import get_relevant_reviews
from services.llm_service import parse_query, summarize_reviews, explain_recommendation


class AgentState(TypedDict, total=False):
    user_query: str
    latitude: float
    longitude: float
    filters: dict
    explicit_filters: dict
    max_distance_km: float
    candidates: list[dict]
    top_results: list[dict]


def node_parse_query(state: AgentState) -> AgentState:
    parsed = parse_query(state["user_query"]) if state.get("user_query") else {}
    explicit = state.get("explicit_filters") or {}
    parsed.update({k: v for k, v in explicit.items() if v not in (None, [], "")})
    state["filters"] = parsed
    return state


def node_search_restaurants(state: AgentState) -> AgentState:
    max_km = state.get("max_distance_km", 20.0)
    filters = state.get("filters", {})

    # Build a keyword from parsed dish/cuisine terms so the search itself
    # targets the right food type (e.g. "biryani") instead of showing
    # generic nearby places and filtering afterward.
    keyword_parts = (filters.get("dish_keywords") or []) + (filters.get("cuisine_keywords") or [])
    keyword = " ".join(keyword_parts).strip() or None

    state["candidates"] = get_nearby_restaurants(
        state["latitude"], state["longitude"], max_distance_km=max_km, keyword=keyword
    )
    return state


def node_apply_filters(state: AgentState) -> AgentState:
    filters = state.get("filters", {})
    candidates = state["candidates"]

    if filters.get("max_price_level"):
        filtered = [c for c in candidates if c.get("price_level", 2) <= filters["max_price_level"]]
        if filtered:
            candidates = filtered

    if filters.get("must_be_open"):
        filtered = [c for c in candidates if c.get("is_open")]
        if filtered:
            candidates = filtered

    if filters.get("requires_parking"):
        filtered = [c for c in candidates if c.get("has_parking")]
        if filtered:
            candidates = filtered

    keywords = [k.lower() for k in (filters.get("cuisine_keywords") or []) + (filters.get("dish_keywords") or [])]
    if keywords:
        def matches(c):
            haystack = f"{c.get('cuisine', '')} {c.get('popular_dishes', '')} {c.get('name', '')}".lower()
            return any(k in haystack for k in keywords)
        filtered = [c for c in candidates if matches(c)]
        if filtered:
            candidates = filtered

    state["candidates"] = candidates if candidates else state["candidates"]
    return state


def node_rank_top_n(state: AgentState) -> AgentState:
    candidates = state["candidates"]

    def score(c):
        rating = c.get("rating", 0) or 0
        distance = c.get("distance_km", 0) or 0
        return rating - (distance * 0.1)

    ranked = sorted(candidates, key=score, reverse=True)
    state["top_results"] = ranked[:TOP_N_RECOMMENDATIONS]
    return state


def node_enrich_with_ai(state: AgentState) -> AgentState:
    top_results = state["top_results"]
    enriched = []

    for rank, restaurant in enumerate(top_results, start=1):
        reviews = get_relevant_reviews(restaurant.get("id")) if restaurant.get("id") else []
        restaurant = dict(restaurant)
        peers = [r for r in top_results if r is not top_results[rank - 1]]

        try:
            restaurant["review_summary"] = summarize_reviews(restaurant["name"], reviews)
            restaurant["ai_reason"] = explain_recommendation(
                restaurant, rank, state["user_query"], peers=peers
            )
        except RuntimeError:
            restaurant["review_summary"] = "(LLM key not set — no AI summary available)"
            restaurant["ai_reason"] = "(LLM key not set — no AI reasoning available)"

        enriched.append(restaurant)

    state["top_results"] = enriched
    return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("parse_query", node_parse_query)
    graph.add_node("search_restaurants", node_search_restaurants)
    graph.add_node("apply_filters", node_apply_filters)
    graph.add_node("rank_top_n", node_rank_top_n)
    graph.add_node("enrich_with_ai", node_enrich_with_ai)

    graph.set_entry_point("parse_query")
    graph.add_edge("parse_query", "search_restaurants")
    graph.add_edge("search_restaurants", "apply_filters")
    graph.add_edge("apply_filters", "rank_top_n")
    graph.add_edge("rank_top_n", "enrich_with_ai")
    graph.add_edge("enrich_with_ai", END)

    return graph.compile()


_compiled_graph = None


def run_agent(
    user_query: str,
    latitude: float,
    longitude: float,
    explicit_filters: dict = None,
    max_distance_km: float = 20.0,
) -> list[dict]:
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()

    initial_state: AgentState = {
        "user_query": user_query,
        "latitude": latitude,
        "longitude": longitude,
        "explicit_filters": explicit_filters or {},
        "max_distance_km": max_distance_km,
    }
    final_state = _compiled_graph.invoke(initial_state)
    return final_state.get("top_results", [])