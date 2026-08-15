"""
Custom CSS for SmartDine AI — colorful gradient background, styled cards,
decorative touches, and food-themed visual polish.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;900&display=swap');

* {
    font-family: 'Poppins', sans-serif;
}

/* Animated gradient background */
.stApp {
    background: linear-gradient(-45deg, #fff5e6, #ffe0d6, #ffd6e8, #e6d9ff, #fff0e6);
    background-size: 400% 400%;
    animation: gradientShift 18s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Hero title block */
h1 {
    background: linear-gradient(90deg, #ff512f, #f09819, #ff512f);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-weight: 900 !important;
    font-size: 3em !important;
    animation: shimmer 4s linear infinite;
}
@keyframes shimmer {
    to { background-position: 200% center; }
}

.stCaption, [data-testid="stCaptionContainer"] {
    font-size: 1.05em !important;
    color: #7a5c8e !important;
}

h2, h3 {
    color: #6a0dad !important;
    font-weight: 700 !important;
}

/* Recommendation cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px !important;
    box-shadow: 0 10px 30px rgba(255, 81, 47, 0.18);
    border: 2px solid rgba(255, 149, 25, 0.25) !important;
    padding: 10px;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-6px) scale(1.01);
    box-shadow: 0 16px 40px rgba(255, 81, 47, 0.28);
}

/* Rounded restaurant images */
div[data-testid="stImage"] img {
    border-radius: 16px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

/* Primary buttons */
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #ff512f, #f09819);
    border: none;
    border-radius: 30px;
    font-weight: 700;
    box-shadow: 0 6px 18px rgba(255, 81, 47, 0.4);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stButton > button[kind="primary"]:hover {
    transform: scale(1.04);
    box-shadow: 0 8px 22px rgba(255, 81, 47, 0.55);
}

.stButton > button {
    border-radius: 20px;
    font-weight: 600;
}

.stLinkButton > a {
    border-radius: 20px !important;
    font-weight: 700 !important;
    transition: transform 0.15s ease;
}
.stLinkButton > a:hover {
    transform: scale(1.03);
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 14px;
}

/* Distance badge */
.distance-badge {
    display: inline-block;
    background: linear-gradient(90deg, #6a0dad, #a663cc);
    color: white;
    padding: 5px 16px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 0.9em;
    margin: 6px 0;
    box-shadow: 0 3px 10px rgba(106, 13, 173, 0.3);
}

/* Medal rank badges */
.rank-badge {
    font-size: 1.4em;
    margin-right: 6px;
}

/* Expander styling */
div[data-testid="stExpander"] {
    border-radius: 14px !important;
    border: 1px solid rgba(255, 149, 25, 0.2) !important;
    background: rgba(255, 255, 255, 0.6);
}

/* Decorative divider */
hr {
    border: none;
    height: 3px;
    background: linear-gradient(90deg, transparent, #ff512f, #f09819, #ff512f, transparent);
    border-radius: 3px;
}

/* Multiselect / select chips */
span[data-baseweb="tag"] {
    background: linear-gradient(90deg, #ff512f, #f09819) !important;
    border-radius: 12px !important;
}
</style>
"""