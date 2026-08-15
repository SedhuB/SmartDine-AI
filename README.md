🍽️ SmartDine AI
Intelligent Restaurant Discovery & Recommendation System using LLM, RAG, and Agentic AI
SmartDine AI is a location-aware restaurant recommendation app that goes beyond simple search — it uses an AI agent to understand natural language requests, ground its answers in real reviews, explain why each restaurant was recommended, and justify why lower-ranked options weren't picked first (Explainable AI).
---
✨ Features
Core
Automatic location detection — browser geolocation, with a place-name search fallback (type "Sirumugai, Coimbatore" instead of coordinates)
Reverse & forward geocoding — real addresses via Google Geocoding API, not raw lat/lon
Natural language search — "Best biryani under ₹500", "family restaurant near me", etc.
Structured preference filters — categorized cuisine/dish picker (Non-Veg, Seafood, Vegetarian, Vegan/Jain, Tamil Nadu Tiffin, South Indian Meals, Street Food, Chinese, Desserts, Beverages), budget, vibe, open-now, parking, adjustable search radius
Top 3 AI recommendations — image, rating, distance, price, open/closed status, AI-generated reasoning
Side-by-side comparison table across all recommended restaurants
AI review summaries — grounded in real review text via RAG, not hallucinated
Google Maps integration — "View Route" (route preview) and "Start Navigation" (turn-by-turn) buttons, both using real origin + destination for accurate street routing
Real restaurant photos via Google Places API
Agentic AI pipeline — LangGraph orchestrates: parse query → search → filter → rank → retrieve reviews → explain → return Top 3
"Why Not?" Explainable AI (XAI) — click any lower-ranked pick to see a factual, LLM-generated explanation of why it wasn't ranked #1
Added enhancements
Recent searches sidebar — last 5 searches this session, one-click to redo
Group budget calculator — "For 4 people, expect ~₹1,120–₹1,820 total" based on price level
Colorful, animated UI — gradient background, styled cards, hover effects, custom theme
LangSmith tracing — full observability into every step of the agent's reasoning, viewable at smith.langchain.com
Infrastructure
SQLite database — local restaurant storage, supplements live Places API data
FAISS + local embeddings (RAG) — semantic search over reviews using `sentence-transformers`, fully offline/free
Distance-capped, radius-adjustable search — never shows unrealistically far restaurants
Graceful degradation — clear messaging if an API key is missing or a service fails, instead of crashing
---
🧠 Tech Stack
Layer	Technology
UI	Streamlit
LLM	Google Gemini (`google-genai`), model: `gemini-flash-lite-latest`
Agent Orchestration	LangGraph (`StateGraph`)
Observability	LangSmith
RAG	FAISS + `sentence-transformers` (local embeddings, no API cost)
Restaurant Data	Google Places API (New) — Nearby Search & Text Search
Geocoding	Google Geocoding API (reverse + forward)
Database	SQLite
Location (browser)	`streamlit-js-eval` (Geolocation API)
---
📁 Project Structure
```
smartdine-ai/
├── app.py                       # Streamlit entry point — UI + orchestration
├── config.py                    # Environment/config loader
├── requirements.txt
├── .env                         # API keys (not committed — see .gitignore)
├── .gitignore
│
├── database/
│   ├── db.py                    # SQLite schema + CRUD
│   └── seed_data.py             # Demo/fallback restaurant data
│
├── services/
│   ├── location_service.py      # Reverse & forward geocoding (Google Geocoding API)
│   ├── restaurant_api.py        # Google Places API — Nearby & Text Search
│   ├── rag_service.py           # FAISS index + review retrieval
│   └── llm_service.py           # Gemini calls: query parsing, summaries, reasoning, XAI
│
├── agent/
│   └── langgraph_agent.py       # LangGraph agentic pipeline
│
├── components/
│   └── ui_components.py         # Streamlit rendering (cards, comparison table)
│
├── utils/
│   ├── helpers.py                # Distance, pricing, Maps URLs, group budget calc
│   ├── image_handler.py          # Real Places photos + placeholder fallback
│   ├── cuisine_data.py           # Categorized Tamil Nadu / Indian dish data
│   └── theme.py                  # Custom CSS styling
│
└── data/                        # Auto-created: SQLite DB, FAISS index
```
---
⚙️ Setup
1. Clone and create a virtual environment
```bash
git clone https://github.com/YOUR_USERNAME/smartdine-ai.git
cd smartdine-ai
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```
2. Install dependencies
```bash
pip install -r requirements.txt
```
3. Set up API keys
Create a `.env` file in the project root:
```
# Gemini (LLM) — free, from aistudio.google.com
GOOGLE_API_KEY=your_gemini_key_here
GEMINI_MODEL=gemini-flash-lite-latest

# Google Cloud — Places API (New) + Geocoding API, from console.cloud.google.com
GOOGLE_MAPS_API_KEY=your_places_and_geocoding_key_here

# LangSmith (optional, for agent tracing) — free, from smith.langchain.com
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_PROJECT=SmartDine-AI
```
4. Run the app
```bash
streamlit run app.py
```
---
🔑 API Keys Required
Key	Where to get it	Cost
`GOOGLE_API_KEY` (Gemini)	aistudio.google.com	Free tier, no card required
`GOOGLE_MAPS_API_KEY` (Places + Geocoding)	console.cloud.google.com	Requires billing account linked (free tier usage available)
`LANGCHAIN_API_KEY` (LangSmith, optional)	smith.langchain.com	Free for personal use
---
🏗️ How the Agent Works
The core recommendation flow is a LangGraph `StateGraph` with five nodes:
```
parse_query → search_restaurants → apply_filters → rank_top_n → enrich_with_ai
```
parse_query — Gemini extracts structured filters (cuisine, budget, open-now, parking, vibe) from the natural language query
search_restaurants — queries Google Places (Text Search for specific dishes, Nearby Search otherwise)
apply_filters — narrows candidates by price, hours, parking, and cuisine keywords
rank_top_n — scores by rating and distance, returns the top 3
enrich_with_ai — retrieves relevant reviews (RAG via FAISS), generates review summaries and peer-aware "AI Reason" explanations for each pick
Every step is traced in LangSmith, giving full visibility into the agent's reasoning for debugging and demonstration purposes.
---
📌 Known Limitations
Restaurant ratings/photos depend on Google Places API coverage, which can be sparse in some rural areas
Laptop geolocation (no GPS chip) can be inaccurate — the app provides a place-name search fallback for this reason
Free-tier LLM and Places API usage is subject to rate limits
---
🎓 Project Context
Built as a final academic project demonstrating: live API integration, LLM-powered reasoning, RAG for grounded answers, agentic AI workflows, location-aware recommendations, and Explainable AI (XAI) — all wrapped in a polished Streamlit interface.