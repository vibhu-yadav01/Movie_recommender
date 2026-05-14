# Netflix-Style Movie Recommendation System - Enhanced
import os
import time
import json
import pickle
import requests
import tempfile
import uuid
import shutil
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
import os
load_dotenv()
# Component path setup
COMPONENT_PATH = os.path.join(
    os.path.dirname(__file__),
    "movie_carousel_component", "template", "movie_carousel", "frontend", "build"
)

def _ensure_component_build():
    try:
        os.makedirs(COMPONENT_PATH, exist_ok=True)
        index_html = os.path.join(COMPONENT_PATH, "index.html")
        assets_js = os.path.join(COMPONENT_PATH, "assets", "index.js")
        assets_css = os.path.join(COMPONENT_PATH, "assets", "index.css")
        if not os.path.exists(index_html) and os.path.exists(assets_js):
            html = """
<!DOCTYPE html>
<html lang=\"en\">
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>Movie Carousel</title>
    <link rel=\"stylesheet\" href=\"assets/index.css\">
  </head>
  <body>
    <div id=\"root\"></div>
    <script type=\"module\" src=\"assets/index.js\"></script>
  </body>
</html>
"""
            with open(index_html, "w", encoding="utf-8") as f:
                f.write(html)
    except Exception as e:
        print(f"[component_build] ensure failed: {e}")

_ensure_component_build()
# Page config - MUST be first Streamlit command
st.set_page_config(
    page_title="🎬 MoodieFlix - Your Movie Companion",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

movie_carousel = components.declare_component("movie_carousel", path=COMPONENT_PATH)

# --- NETFLIX/PRIME VIDEO DARK THEME ---
st.markdown(
    """<style>
    /* Netflix Dark Theme */
    :root {
        --netflix-red: #e50914;
        --netflix-black: #141414;
        --netflix-dark: #000000;
        --netflix-gray: #2f2f2f;
        --netflix-light-gray: #808080;
    }

    .stApp { 
        background-color: var(--netflix-black) !important; 
        color: #fff !important; 
        font-family: 'Netflix Sans', 'Helvetica Neue', Arial, sans-serif !important; 
    }

    div.block-container { 
        background-color: var(--netflix-black) !important; 
        padding-top: 3.5rem !important; 
        color: #fff !important; 
        max-width: 100% !important;
    }
    
    /* Hamburger Menu Styling */
    section[data-testid="stSidebar"] { 
        background-color: var(--netflix-dark) !important; 
        border-right: 1px solid var(--netflix-gray) !important;
    }

    section[data-testid="stSidebar"] > div {
        background-color: var(--netflix-dark) !important;
    }

    h1, h2, h3, h4, h5, h6 { 
        color: #fff !important; 
        font-weight: 700 !important; 
    }

    p, span, label, div { color: #e5e5e5 !important; }

    /* Custom Navbar */
    .netflix-navbar {
        background: linear-gradient(180deg, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.7) 100%);
        padding: 0.6rem 1.2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        position: sticky;
        top: 0;
        z-index: 999;
        border-bottom: 1px solid var(--netflix-gray);
    }

    .netflix-logo {
        font-size: 2rem;
        font-weight: 900;
        color: var(--netflix-red);
        text-shadow: 2px 2px 4px rgba(229, 9, 20, 0.5);
    }

    .search-container { flex: 1; max-width: 680px; margin: 0 1rem; }

    /* Button Styling */
    .stButton button {
        background: var(--netflix-red);
        border: none !important;
        color: #fff !important;
        border-radius: 4px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .stButton button:hover {
        background: #f40612 !important;
        transform: scale(1.05);
        box-shadow: 0 4px 8px rgba(229, 9, 20, 0.4) !important;
    }

    /* Search Input - higher contrast for visibility */
    input {
        background-color: rgba(0,0,0,0.6) !important;
        color: #ffffff !important;
        border-radius: 6px !important;
        border: 2px solid rgba(255,255,255,0.45) !important;
        padding: 0.8rem 1rem !important;
        font-size: 1rem !important;
    }

    input::placeholder { color: rgba(255,255,255,0.8) !important; }

    input:focus {
        outline: none !important;
        border-color: #ffffff !important;
        box-shadow: 0 0 10px rgba(255,255,255,0.35) !important;
    }

    /* Selectbox Styling */
    select, .stSelectbox div[data-baseweb="select"] > div {
        background-color: var(--netflix-gray) !important;
        color: #fff !important;
        border-radius: 4px !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
    }

    div[data-testid="stSelectbox"] ul li {
        background-color: var(--netflix-gray) !important;
        color: #fff !important;
        padding: 8px 14px;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        transition: background 0.2s;
    }

    div[data-testid="stSelectbox"] ul li:hover {
        background-color: var(--netflix-red) !important;
        color: #fff !important;
    }

    /* Expander Styling */
    [data-testid="stExpander"] {
        background-color: var(--netflix-gray) !important;
        border-radius: 4px !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    ::-webkit-scrollbar-track {
        background: var(--netflix-dark);
    }
    ::-webkit-scrollbar-thumb {
        background-color: var(--netflix-gray);
        border-radius: 10px;
        border: 2px solid var(--netflix-dark);
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--netflix-light-gray);
    }

    /* Section Headers */
    .section-header {
        font-size: 1.4rem;
        font-weight: 700;
        color: #e5e5e5;
        margin: 2rem 0 1rem 0;
        padding-left: 1rem;
    }

    /* Mobile Responsive */
    @media (max-width: 768px) {
        .netflix-navbar {
            padding: 0.8rem 1rem;
            flex-direction: column;
            gap: 1rem;
        }
        .netflix-logo {
            font-size: 1.5rem;
        }
        .search-container {
            margin: 0;
            width: 100%;
        }
        div.block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        .section-header {
            font-size: 1.1rem;
            padding-left: 0.5rem;
        }
    }
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    /* header {visibility: hidden;}*/ 
    
    /* Hide sidebar toggle / collapsed control completely */
    [data-testid="collapsedControl"],
    button[title="Open sidebar"],
    button[title="Close sidebar"] {
        display: none !important;
    }
    </style>""",
    unsafe_allow_html=True,
)


# Utility functions
def genre_list(genres):
    if isinstance(genres, list):
        return genres
    if isinstance(genres, str):
        return [g.strip() for g in genres.split(",")]
    return []


def extract_video_id(url):
    """Extract YouTube video ID from various URL formats."""
    if not url or not isinstance(url, str):
        return None
    url = url.strip()
    if "watch?v=" in url:
        return url.split("watch?v=")[-1].split("&")[0]
    if "youtu.be/" in url:
        return url.split("youtu.be/")[-1].split("?")[0].split("&")[0]
    if "/embed/" in url:
        return url.split("/embed/")[-1].split("?")[0].split("&")[0]
    if len(url) == 11 and all(c.isalnum() or c in ["-", "_"] for c in url):
        return url
    return None


# Setup requests session with retry logic
session = requests.Session()
retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retries)
session.mount("http://", adapter)
session.mount("https://", adapter)


# JSON cache helper functions
def save_json(filename, data):
    try:
        dir_name = os.path.dirname(filename) or "."
        os.makedirs(dir_name, exist_ok=True)
        tmp_path = os.path.join(dir_name, f"tmp_{uuid.uuid4().hex}.json")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(dict(data), f, indent=2)
        shutil.move(tmp_path, filename)
    except Exception as e:
        print(f"[save_json] Failed to save {filename}: {e}")


def load_json(filename, default):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[load_json] Failed to load {filename}: {e}")
            return default
    return default


# Constants
API_KEY = os.getenv("API_KEY")
CACHE_FILE = "movie_cache.json"
WATCHLIST_FILE = "watchlist.json"
PREFS_FILE = "prefs.json"
WATCH_HISTORY_FILE = "watch_history.json"
CACHE_TTL = 6 * 3600  # 6 hours

# Load pickle files for recommendations
try:
    movies_dict = pickle.load(open("movies.pkl", "rb"))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open("similarity.pkl", "rb"))
    movie_id_to_index = {int(r.movie_id): idx for idx, r in movies.iterrows()}
except Exception as e:
    st.error(f"⚠️ Error loading movie data files: {e}")
    st.stop()

# Initialize session state
if "cache" not in st.session_state:
    st.session_state.cache = load_json(CACHE_FILE, {})

if "watchlist" not in st.session_state:
    st.session_state.watchlist = load_json(WATCHLIST_FILE, [])

if "prefs" not in st.session_state:
    st.session_state.prefs = load_json(PREFS_FILE, {})

if "watch_history" not in st.session_state:
    st.session_state.watch_history = load_json(WATCH_HISTORY_FILE, [])

if "search_query" not in st.session_state:
    st.session_state.search_query = ""

if "search_results" not in st.session_state:
    st.session_state.search_results = []

if "show_search_results" not in st.session_state:
    st.session_state.show_search_results = False

if "current_trailer_id" not in st.session_state:
    st.session_state.current_trailer_id = None

if "show_recommendations" not in st.session_state:
    st.session_state.show_recommendations = False

if "refresh_lock" not in st.session_state:
    st.session_state.refresh_lock = False

# Initialize movie categories in session state
categories = [
    "popular_general", "popular_flicks", "popular_comedy", "animation_movies",
    "fantasy_movies", "bollywood_movies", "hollywood_movies", "bollywood_classics",
    "webseries", "motivational", "india_trending", "horror_movies", "romance_movies",
    "documentaries", "top_rated", "coming_soon"
]

for cat in categories:
    if cat not in st.session_state:
        st.session_state[cat] = []

cache = st.session_state.cache

# Fetch movie details from TMDB with 6h TTL
def fetch_movie_details(movie_id, movie_name="", media_type=None, language=None):
    """Fetch details from TMDB with caching and fallbacks."""
    mid_s = str(int(movie_id))
    try:
        if mid_s in cache and isinstance(cache[mid_s], dict) and cache[mid_s].get("poster"):
            # Enforce TTL of 6 hours for details
            ts = cache[mid_s].get("_cached_at")
            if ts and (time.time() - float(ts)) < CACHE_TTL:
                return cache[mid_s]

        media_type = media_type if media_type in ["movie", "tv"] else "movie"
        lang = language or "en-US"

        base_url = f"https://api.themoviedb.org/3/{media_type}/{movie_id}"
        url = f"{base_url}?api_key={API_KEY}&language={lang}"
        video_url = f"{base_url}/videos?api_key={API_KEY}&language={lang}"

        resp = session.get(url, timeout=15)
        # If tv endpoint returns 404, fall back to movie endpoint
        if resp.status_code == 404 and media_type == "tv":
            media_type = "movie"
            base_url = f"https://api.themoviedb.org/3/{media_type}/{movie_id}"
            url = f"{base_url}?api_key={API_KEY}&language={lang}"
            video_url = f"{base_url}/videos?api_key={API_KEY}&language={lang}"
            resp = session.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json() or {}

        poster_path = data.get("poster_path", "")
        poster = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "https://via.placeholder.com/500x750?text=No+Image"

        trailer = None
        try:
            video_resp = session.get(video_url, timeout=15)
            if video_resp.status_code == 200:
                for v in video_resp.json().get("results", []):
                    if v.get("site") == "YouTube" and v.get("type") in ("Trailer", "Teaser"):
                        trailer = f"https://www.youtube.com/watch?v={v.get('key')}"
                        break
        except Exception:
            trailer = None

        overview = data.get("overview") or ""
        if not overview and lang != "en-US":
            try:
                eng_resp = session.get(f"{base_url}?api_key={API_KEY}&language=en-US", timeout=10)
                if eng_resp.status_code == 200:
                    overview = eng_resp.json().get("overview") or ""
            except Exception:
                pass

        if not trailer and movie_name:
            trailer = f"https://www.youtube.com/results?search_query={movie_name.replace(' ', '+') + '+trailer'}"

        genres = ", ".join([g["name"] for g in data.get("genres", [])]) if data.get("genres") else "Not available"

        details = {
            "title": movie_name or data.get("title") or data.get("name", "Unknown"),
            "poster": poster,
            "overview": overview or "No description available.",
            "release_date": data.get("release_date") or data.get("first_air_date") or "Unknown",
            "rating": data.get("vote_average", "N/A"),
            "genres": genres,
            "trailer": trailer or ""
        }

        details["_cached_at"] = time.time()
        cache[mid_s] = details
        #save_json(CACHE_FILE, cache)
        return details

    except Exception as e:
        print(f"[fetch_movie_details] Error for ID {movie_id}: {e}")
        if mid_s in cache and isinstance(cache[mid_s], dict):
            return cache[mid_s]
        return {
            "title": movie_name or "Unknown",
            "poster": "https://via.placeholder.com/500x750?text=No+Image",
            "overview": "No description available.",
            "release_date": "Unknown",
            "rating": "N/A",
            "genres": "Not available",
            "trailer": f"https://www.youtube.com/results?search_query={movie_name.replace(' ', '+') + '+trailer'}" if movie_name else "",
            "_cached_at": time.time()
        }


def get_movies_for_carousel(movies_list):
    """Format movies for carousel consumption."""
    display = []
    for m in movies_list:
        d = m.get("details") or {}
        mid = m.get("id") or m.get("movie_id") or None

        poster_url = (d.get("poster") or "").strip() if isinstance(d, dict) else ""
        if not poster_url or not poster_url.startswith("http"):
            poster_url = "https://via.placeholder.com/500x750?text=No+Image"

        trailer_url_raw = d.get("trailer") or ""
        vid_id = extract_video_id(trailer_url_raw)
        trailer_watch = ""
        trailer_embed = ""
        if vid_id:
            trailer_watch = f"https://www.youtube.com/watch?v={vid_id}"
            trailer_embed = f"https://www.youtube-nocookie.com/embed/{vid_id}?rel=0"
        else:
            trailer_watch = trailer_url_raw or ""
            trailer_embed = ""

        overview = (d.get("overview") or "No overview available.") if isinstance(d, dict) else "No overview available."
        if len(overview) > 300:
            overview_short = overview[:200].rsplit(" ", 1)[0] + "..."
        else:
            overview_short = overview

        genres_field = d.get("genres", "")
        if isinstance(genres_field, list):
            genres_str = ", ".join(genres_field)
        else:
            genres_str = genres_field or ""

        display.append({
            "id": mid,
            "title": (d.get("title") or m.get("title") or "Untitled"),
            "poster": poster_url,
            "rating": d.get("rating", d.get("vote_average", "N/A")),
            "genres": genres_str,
            "trailerUrl": trailer_watch,
            "trailerEmbed": trailer_embed,
            "overview": overview_short,
            "release_date": d.get("release_date", "Unknown"),
            "liked": m.get("liked", False),
            "disliked": m.get("disliked", False),
            "inWatchlist": m.get("inWatchlist", False)
        })
    return display


def last_updated_text(cache_key):
    """Display when cache was last updated."""
    item = st.session_state.cache.get(cache_key)
    if not item or "_cached_at" not in item:
        return "Not cached yet"
    age = (time.time() - item["_cached_at"]) / 3600
    if age >= 6:
        return "Cache expired (refreshing...)"
    if age < 1:
        return f"Updated {int(age * 60)}m ago"
    return f"Updated {int(age)}h ago"


def get_dynamic_popular(limit=12, pages=(1, 2, 3), include_trending=True, category="hollywood", force=False):
    """Fetch movies dynamically by category with caching."""
    cache_key = f"dynamic_popular_{category}_{''.join(map(str, pages))}{'t' if include_trending else 'n'}"
    cached_item = cache.get(cache_key, {})

    if not force and cached_item and "_cached_at" in cached_item:
        age = time.time() - cached_item["_cached_at"]
        if age < CACHE_TTL:
            return cached_item["data"]

    results = []
    candidates = []
    seen_ids = set()

    def fetch_movies(url_template, pages):
        items = []
        for p in pages:
            try:
                r = session.get(url_template.format(API_KEY, p), timeout=15)
                if r.status_code == 200:
                    items.extend(r.json().get("results", []))
            except requests.exceptions.RequestException as e:
                print(f"[Fetch] Request failed: {e}")
                time.sleep(1.5)
        return items

    try:
        if category == "bollywood":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_original_language=hi&page={}", pages)
        elif category == "hollywood":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_original_language=en&page={}", pages)
        elif category == "webseries":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/tv?api_key={}&with_origin_country=IN&with_original_language=hi&sort_by=popularity.desc&vote_average.gte=6&page={}",
                pages)
        elif category == "classics":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_original_language=hi&primary_release_date.lte=2000-01-01&page={}",
                pages)
        elif category == "horror":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_genres=27&sort_by=popularity.desc&page={}",
                pages)
        elif category == "romance":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_genres=10749&sort_by=popularity.desc&page={}",
                pages)
        elif category == "documentary":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_genres=99&sort_by=vote_average.desc&vote_count.gte=100&page={}",
                pages)
        elif category == "top_rated":
            candidates = fetch_movies("https://api.themoviedb.org/3/movie/top_rated?api_key={}&page={}", pages)
        elif category == "coming_soon":
            import datetime
            future_date = (datetime.datetime.now() + datetime.timedelta(days=90)).strftime("%Y-%m-%d")
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            candidates = fetch_movies(
                f"https://api.themoviedb.org/3/discover/movie?api_key={{}}&primary_release_date.gte={today}&primary_release_date.lte={future_date}&sort_by=popularity.desc&page={{}}",
                pages
            )
        elif category == "mix":
            candidates = fetch_movies(
                "https://api.themoviedb.org/3/discover/movie?api_key={}&with_original_language=hi&page={}", [1, 2]) + \
                         fetch_movies(
                             "https://api.themoviedb.org/3/discover/movie?api_key={}&with_original_language=en&page={}",
                             [1, 2])
        elif category == "india_trending":
            r = session.get(f"https://api.themoviedb.org/3/trending/all/day?api_key={API_KEY}", timeout=15)
            if r.status_code == 200:
                candidates = [m for m in r.json().get("results", []) if "title" in m or "name" in m]
        elif category == "motivational":
            keyword_ids = ["9715", "6075", "9672", "33432", "195408", "4379", "11010", "33471"]
            candidates = []
            for kw in keyword_ids:
                try:
                    r = session.get(
                        f"https://api.themoviedb.org/3/discover/movie?api_key={API_KEY}&language=hi-IN&region=IN&sort_by=popularity.desc&with_original_language=hi&with_keywords={kw}&page=1",
                        timeout=15)
                    if r.status_code == 200:
                        candidates.extend(r.json().get("results", []))
                except Exception as e:
                    print(f"[Motivational] Failed for keyword {kw}: {e}")
            unique = set()
            candidates = [m for m in candidates if not (m["id"] in unique or unique.add(m["id"]))]
            if len(candidates) < 10:
                fallback_titles = [
                    "Chak De! India", "M.S. Dhoni: The Untold Story", "Bhag Milkha Bhag",
                    "Lakshya", "Lagaan", "Swades", "Mary Kom", "Neerja"
                ]
                for title in fallback_titles:
                    try:
                        r = session.get(
                            f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={title}&language=hi-IN",
                            timeout=10)
                        if r.status_code == 200 and r.json().get("results"):
                            candidates.append(r.json()["results"][0])
                    except Exception:
                        pass
            unique = set()
            candidates = [m for m in candidates if not (m["id"] in unique or unique.add(m["id"]))]
        else:
            candidates = fetch_movies("https://api.themoviedb.org/3/movie/popular?api_key={}&language=en-US&page={}",
                                      pages)

        if include_trending and category not in {"india_trending", "motivational"}:
            r = session.get(f"https://api.themoviedb.org/3/trending/movie/day?api_key={API_KEY}", timeout=15)
            if r.status_code == 200:
                for m in r.json().get("results", []):
                    mid = m.get("id")
                    if mid not in seen_ids:
                        seen_ids.add(mid)
                        candidates.append(m)

        final_candidates = []
        seen = set()
        for m in candidates:
            mid = m.get("id")
            if mid and mid not in seen:
                seen.add(mid)
                final_candidates.append(m)

        import random
        random.shuffle(final_candidates)
        selected = final_candidates[:limit]

        for m in selected:
            title = m.get("title") or m.get("name", "")
            lang = "hi-IN" if category in {"bollywood", "webseries", "classics", "motivational"} else "en-US"
            media_type = "tv" if category == "webseries" else "movie"
            det = fetch_movie_details(m["id"], movie_name=title, media_type=media_type, language=lang)
            results.append({"id": m["id"], "title": title, "details": det})

        cache[cache_key] = {"data": results, "_cached_at": time.time()}
        #save_json(CACHE_FILE, cache)
        return results

    except Exception as e:
        print(f"[get_dynamic_popular] Exception: {e}")
        return cached_item.get("data", [])


def _persist_prefs_and_history():
    """Save preferences and watch history."""
    try:
        prefs_data = st.session_state.get("prefs", {})
        history_data = st.session_state.get("watch_history", [])
        if not isinstance(prefs_data, dict):
            prefs_data = {}
        if not isinstance(history_data, list):
            history_data = []
        save_json(PREFS_FILE, prefs_data)
        save_json(WATCH_HISTORY_FILE, history_data)
    except Exception as e:
        print(f"[persist] Failed saving prefs/history: {e}")


def record_event_and_pref(mid, title, event_type, extra=None):
    """Record user interaction events."""
    mid_s = str(int(mid))
    prefs_local = st.session_state.prefs
    if mid_s not in prefs_local:
        prefs_local[mid_s] = {"title": title, "likes": 0, "dislikes": 0, "last_interaction": None}

    if event_type == "like":
        prefs_local[mid_s]["likes"] = prefs_local[mid_s].get("likes", 0) + 1
    elif event_type == "dislike":
        prefs_local[mid_s]["dislikes"] = prefs_local[mid_s].get("dislikes", 0) + 1

    prefs_local[mid_s]["last_interaction"] = {"type": event_type, "timestamp": int(time.time()), "extra": extra or {}}

    st.session_state.watch_history.append({
        "movie_id": mid_s,
        "title": title,
        "event": event_type,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "extra": extra or {}
    })
    _persist_prefs_and_history()


def like_movie(mid, title, source=None):
    mid_s = str(mid)
    prefs = st.session_state.prefs
    if mid_s not in prefs:
        prefs[mid_s] = {"title": title, "likes": 0, "dislikes": 0, "last_interaction": None}
    old_likes = prefs[mid_s]["likes"]
    if prefs[mid_s]["likes"]:
        prefs[mid_s]["likes"] = 0
        st.toast("🤍 Removed Like")
    else:
        prefs[mid_s]["likes"] = 1
        prefs[mid_s]["dislikes"] = 0
        st.toast("💚 Liked")
    event_type = "like" if prefs[mid_s]["likes"] else "unlike"
    prefs[mid_s]["last_interaction"] = {"type": event_type, "timestamp": int(time.time()), "source": source}
    st.session_state.prefs = prefs
    # Save asynchronously to avoid blocking UI
    try:
        save_json(PREFS_FILE, prefs)
    except Exception:
        pass
    st.session_state.watch_history.append({
        "movie_id": mid_s,
        "title": title,
        "event": event_type,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "extra": {"source": source} if source else {}
    })
    try:
        save_json(WATCH_HISTORY_FILE, st.session_state.watch_history)
    except Exception:
        pass


def dislike_movie(mid, title, source=None):
    mid_s = str(mid)
    prefs = st.session_state.prefs
    if mid_s not in prefs:
        prefs[mid_s] = {"title": title, "likes": 0, "dislikes": 0, "last_interaction": None}
    if prefs[mid_s]["dislikes"]:
        prefs[mid_s]["dislikes"] = 0
        st.toast("👍 Removed Dislike")
    else:
        prefs[mid_s]["dislikes"] = 1
        prefs[mid_s]["likes"] = 0
        st.toast("🚫 Disliked")
    event_type = "dislike" if prefs[mid_s]["dislikes"] else "undislike"
    prefs[mid_s]["last_interaction"] = {"type": event_type, "timestamp": int(time.time()), "source": source}
    st.session_state.prefs = prefs
    # Save asynchronously to avoid blocking UI
    try:
        save_json(PREFS_FILE, prefs)
    except Exception:
        pass
    st.session_state.watch_history.append({
        "movie_id": mid_s,
        "title": title,
        "event": event_type,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "extra": {"source": source} if source else {}
    })
    try:
        save_json(WATCH_HISTORY_FILE, st.session_state.watch_history)
    except Exception:
        pass


def toggle_watchlist(mid, title=None):
    wl = st.session_state.watchlist
    existing = next((w for w in wl if int(w.get("id")) == int(mid)), None)
    if existing:
        st.session_state.watchlist = [w for w in wl if int(w.get("id")) != int(mid)]
        st.toast(f"❌ Removed '{existing['title']}' from Watchlist")
        is_in_watchlist = False
    else:
        if not title:
            st.error("Title required to add movie to Watchlist!")
            return
        st.session_state.watchlist.append({"id": int(mid), "title": title})
        st.toast(f"✅ Added '{title}' to Watchlist")
        record_event_and_pref(mid, title, "watchlist_add")
        is_in_watchlist = True
    # Save asynchronously to avoid blocking UI
    try:
        save_json(WATCHLIST_FILE, st.session_state.watchlist)
    except Exception:
        pass
    return is_in_watchlist


def play_global_trailer(details, title=None, mid=None, source=None):
    """Play trailer in modal."""
    details = details or {}
    trailer_url = details.get("trailer") or details.get("trailerUrl") or ""
    vid = extract_video_id(trailer_url) or extract_video_id(details.get("trailerEmbed") or "")
    if vid:
        st.session_state.current_trailer_id = mid
        # Persist current trailer details for stable rendering outside carousels
        st.session_state["current_trailer_details"] = details
        # Track where the trailer was initiated from (e.g., 'watchlist' or 'carousel')
        if source:
            st.session_state["trailer_source"] = source
        if mid is not None:
            try:
                record_event_and_pref(mid, title or details.get("title"), "play_trailer")
            except Exception:
                pass
    else:
        st.session_state.current_trailer_id = None
        st.session_state["current_trailer_details"] = {}
        st.session_state["trailer_source"] = None


def compute_personalized_scores():
    """Compute personalization scores based on user interactions."""
    scores = {}
    prefs_local = st.session_state.get("prefs", {})
    if isinstance(prefs_local, dict):
        for mid_s, entry in prefs_local.items():
            if not isinstance(entry, dict):
                continue
            likes = entry.get("likes", 0)
            dislikes = entry.get("dislikes", 0)
            scores[mid_s] = scores.get(mid_s, 0) + 3 * likes - 3 * dislikes

    now = time.time()
    weights = {"play_trailer": 1.5, "watchlist_add": 2.0, "like": 3.0, "dislike": -3.0}
    watch_history = st.session_state.get("watch_history", [])
    for ev in watch_history[-500:]:
        mid_s = str(ev.get("movie_id"))
        ev_type = ev.get("event")
        ts_str = ev.get("timestamp")
        if not mid_s or ev_type not in weights:
            continue
        try:
            ts = time.mktime(time.strptime(ts_str, "%Y-%m-%d %H:%M:%S"))
            age_hours = max(1.0, (now - ts) / 3600.0)
        except Exception:
            age_hours = 1.0
        decay = 1.0 / (1.0 + (age_hours / 24.0))
        scores[mid_s] = scores.get(mid_s, 0) + weights[ev_type] * decay

    if scores:
        maxabs = max(abs(v) for v in scores.values())
        if maxabs > 0:
            scores = {k: v / maxabs for k, v in scores.items()}
    return scores


def recommend_content_based(movie_title, top_k=6):
    """Content-based recommendations using similarity matrix with hybrid scoring.

    Scoring formula (weights sum to 1.0):
      - 0.45 * normalised cosine similarity  (pre-computed matrix)
      - 0.25 * franchise / series boost       (shared significant title words)
      - 0.15 * direct tag-word overlap        (supplement to cosine similarity)
      - 0.10 * title-word overlap ratio       (partial title match)
      - 0.05 * user personalisation boost     (likes / watch-history decay)
    """
    rec_ids, rec_titles, rec_details = [], [], []
    try:
        idx = movies[movies['title'] == movie_title].index[0]
    except Exception:
        return [], [], []

    sim_scores = list(enumerate(similarity[idx]))
    user_scores = compute_personalized_scores()
    max_sim = max(s for _, s in sim_scores) + 1e-6

    # Source movie features for boosting
    source_row = movies.iloc[idx]
    _stopwords = {
        'the', 'a', 'an', 'of', 'and', 'in', 'to', 'is', 'it', 'for',
        'on', 'at', 'by', 'with', 'from', 'as', 'or', 'but', 'not', 'no',
        'part', 'vol', 'vs', 'i', 'ii', 'iii', 'iv', 'v',
    }
    source_title_words = {w for w in movie_title.lower().split() if w not in _stopwords and len(w) > 2}

    # Direct tag-word set for overlap calculation
    source_tags = set(str(source_row.get('tags', '') or '').lower().split())

    hybrid_scores = []
    for i, sim_score in sim_scores:
        if i == idx:
            continue
        try:
            row = movies.iloc[i]
            movie_id = int(row.movie_id)

            # 1. Normalised cosine similarity (pre-computed)
            norm_sim = sim_score / max_sim

            # 2. Title-word overlap ratio
            cand_title_words = {w for w in str(row.get('title', '') or '').lower().split()
                                if w not in _stopwords and len(w) > 2}
            if source_title_words:
                common_title = source_title_words & cand_title_words
                title_overlap = len(common_title) / len(source_title_words)
            else:
                common_title = set()
                title_overlap = 0.0

            # 3. Franchise / series boost – strong signal when 2+ significant words match
            franchise_boost = 0.0
            if len(common_title) >= 3:
                franchise_boost = 1.0      # Very strong: clearly same franchise
            elif len(common_title) >= 2:
                franchise_boost = 0.85     # Strong: likely same franchise / sequel
            elif len(common_title) == 1:
                # Only boost if the shared word is distinctive (4+ chars)
                shared_word = next(iter(common_title))
                if len(shared_word) >= 5:
                    franchise_boost = 0.3  # Moderate: possibly related

            # 4. Direct tag-word overlap (supplement cosine sim with bag-of-words)
            cand_tags = set(str(row.get('tags', '') or '').lower().split())
            tag_overlap = len(source_tags & cand_tags) / len(source_tags) if source_tags else 0.0

            # 5. User personalisation boost
            user_boost = user_scores.get(str(movie_id), 0)

            # Weighted hybrid score
            final_score = (
                0.45 * norm_sim +
                0.25 * franchise_boost +
                0.15 * tag_overlap +
                0.10 * title_overlap +
                0.05 * user_boost
            )

            hybrid_scores.append((i, final_score))

        except Exception:
            hybrid_scores.append((i, sim_score / max_sim))

    sorted_scores = sorted(hybrid_scores, key=lambda x: x[1], reverse=True)
    top_indices = [i for i, _ in sorted_scores[:top_k]]

    for i in top_indices:
        try:
            mid = int(movies.iloc[i].movie_id)
            title = movies.iloc[i].title
            rec_ids.append(mid)
            rec_titles.append(title)
            rec_details.append(fetch_movie_details(mid, title))
        except Exception:
            continue
    return rec_ids, rec_titles, rec_details


def recommend_hybrid(movies_list, user_prefs=None, watch_history=None):
    """Hybrid recommendation: personalized sorting."""
    user_scores = compute_personalized_scores()

    def score_for_movie(movie):
        mid = str(int(movie.get("id") or movie.get("movie_id", 0)))
        return user_scores.get(mid, 0.0)

    return sorted(movies_list, key=score_for_movie, reverse=True)


def safe_slice(category_key, limit=20):
    """Safely return a limited slice of session state data."""
    data = st.session_state.get(category_key)
    if isinstance(data, list):
        return data[:limit]
    return []


def ensure_popular_loaded(force=False):
    """Load all movie categories with caching."""
    if st.session_state.refresh_lock:
        return

    if force or not st.session_state.get("popular_general"):
        fresh_pop = get_dynamic_popular(limit=50, pages=[1, 2, 3], include_trending=True, category="mix", force=True)
        st.session_state.popular_general = recommend_hybrid(fresh_pop, st.session_state.prefs,
                                                            st.session_state.watch_history)

    if not st.session_state.get("popular_flicks"):
        st.session_state.popular_flicks = recommend_hybrid(
            [m for m in st.session_state.popular_general if
             any(g in m["details"]["genres"] for g in ["Action", "Thriller"])][:20],
            st.session_state.prefs, st.session_state.watch_history
        )

    if not st.session_state.get("popular_comedy"):
        st.session_state.popular_comedy = recommend_hybrid(
            [m for m in st.session_state.popular_general if "Comedy" in m["details"]["genres"]][:20],
            st.session_state.prefs, st.session_state.watch_history
        )

    animation_filtered = [
        m for m in st.session_state.popular_general
        if any("anim" in g.lower() for g in genre_list(m["details"]["genres"]))
    ][:20]
    st.session_state.animation_movies = recommend_hybrid(animation_filtered, st.session_state.prefs,
                                                         st.session_state.watch_history)

    fantasy_filtered = [
        m for m in st.session_state.popular_general
        if any("fantasy" in g.lower() for g in genre_list(m["details"]["genres"]))
    ][:20]
    st.session_state.fantasy_movies = recommend_hybrid(fantasy_filtered, st.session_state.prefs,
                                                       st.session_state.watch_history)

    if not st.session_state.get("bollywood_movies"):
        bolly = get_dynamic_popular(limit=20, pages=[1], category="bollywood", force=force)
        st.session_state.bollywood_movies = recommend_hybrid(bolly, st.session_state.prefs,
                                                             st.session_state.watch_history)

    if not st.session_state.get("hollywood_movies"):
        holly = get_dynamic_popular(limit=20, pages=[1], category="hollywood", force=force)
        st.session_state.hollywood_movies = recommend_hybrid(holly, st.session_state.prefs,
                                                             st.session_state.watch_history)

    if not st.session_state.get("bollywood_classics"):
        classics = get_dynamic_popular(limit=20, pages=[1], category="classics", force=force)
        st.session_state.bollywood_classics = recommend_hybrid(classics, st.session_state.prefs,
                                                               st.session_state.watch_history)

    if not st.session_state.get("webseries"):
        ws = get_dynamic_popular(limit=20, pages=[1], category="webseries", force=True)
        st.session_state.webseries = recommend_hybrid(ws, st.session_state.prefs, st.session_state.watch_history)

    if not st.session_state.get("motivational"):
        mot = get_dynamic_popular(limit=20, pages=[1], category="motivational", force=force)
        st.session_state.motivational = recommend_hybrid(mot, st.session_state.prefs, st.session_state.watch_history)

    if not st.session_state.get("india_trending"):
        india = get_dynamic_popular(limit=10, pages=[1], category="india_trending", force=force)
        st.session_state.india_trending = recommend_hybrid(india, st.session_state.prefs,
                                                           st.session_state.watch_history)

    # New categories
    if not st.session_state.get("horror_movies"):
        horror = get_dynamic_popular(limit=20, pages=[1], category="horror", force=force)
        st.session_state.horror_movies = recommend_hybrid(horror, st.session_state.prefs,
                                                          st.session_state.watch_history)

    if not st.session_state.get("romance_movies"):
        romance = get_dynamic_popular(limit=20, pages=[1], category="romance", force=force)
        st.session_state.romance_movies = recommend_hybrid(romance, st.session_state.prefs,
                                                           st.session_state.watch_history)

    if not st.session_state.get("documentaries"):
        docs = get_dynamic_popular(limit=20, pages=[1], category="documentary", force=force)
        st.session_state.documentaries = recommend_hybrid(docs, st.session_state.prefs, st.session_state.watch_history)

    if not st.session_state.get("top_rated"):
        top = get_dynamic_popular(limit=20, pages=[1], category="top_rated", force=force)
        st.session_state.top_rated = recommend_hybrid(top, st.session_state.prefs, st.session_state.watch_history)

    if not st.session_state.get("coming_soon"):
        coming = get_dynamic_popular(limit=20, pages=[1], category="coming_soon", force=force)
        st.session_state.coming_soon = recommend_hybrid(coming, st.session_state.prefs, st.session_state.watch_history)


def render_carousel_react(movies_list, title_text, key_prefix):
    """Render movie carousel with React component."""
    if not movies_list or len(movies_list) == 0:
        return  # Don't render empty sections
    
    st.markdown(f'<div class="section-header">{title_text}</div>', unsafe_allow_html=True)

    scores = compute_personalized_scores()
    movies_list = movies_list or []

    movies_sorted = sorted(
        [m for m in movies_list if isinstance(m, dict)],
        key=lambda m: scores.get(str(m.get("id") or m.get("movie_id", "")), 0),
        reverse=True
    )

    for m in movies_sorted:
        if not m.get("details"):
            try:
                mid = int(m.get("id") or m.get("movie_id") or 0)
                title = m.get("title") or m.get("name") or ""
                if mid:
                    m["details"] = fetch_movie_details(mid, movie_name=title)
                else:
                    m["details"] = {}
            except Exception:
                m["details"] = {}

    # Deduplicate by id to avoid repeats
    seen_ids = set()
    unique_movies_sorted = []
    for m in movies_sorted:
        mid = m.get("id") or m.get("movie_id")
        if not mid or mid in seen_ids:
            continue
        seen_ids.add(mid)
        unique_movies_sorted.append(m)
    
    # Ensure minimum movies for better UX
    if len(unique_movies_sorted) == 0:
        st.info("No movies to display in this section.")
        return

    # Add session state caching for watchlist and prefs status
    watchlist_ids = {int(w.get("id")) for w in st.session_state.watchlist}
    prefs_dict = st.session_state.prefs
    
    for m in unique_movies_sorted:
        mid = m.get("id") or m.get("movie_id")
        m["inWatchlist"] = int(mid) in watchlist_ids if mid else False
        mid_s = str(int(mid)) if mid else ""
        m["liked"] = bool(prefs_dict.get(mid_s, {}).get("likes", 0)) if mid_s else False
        m["disliked"] = bool(prefs_dict.get(mid_s, {}).get("dislikes", 0)) if mid_s else False
    
    movies_for_carousel = get_movies_for_carousel(unique_movies_sorted)
    current_trailer_id = st.session_state.get("current_trailer_id")

    action_data = movie_carousel(
        movies=movies_for_carousel,
        currentTrailerId=current_trailer_id,
        key=key_prefix
    )

    if isinstance(action_data, list):
        action_data = {"action": action_data}

    if action_data:
        action = action_data.get("action")
        mid = action_data.get("movieId")

        movie = next((m for m in movies_sorted if str(m.get("id")) == str(mid)), None)
        title = (movie or {}).get("title") or (movie or {}).get("name") or ""

        if action == "play":
            # Use inline modal inside the carousel; avoid global trailer to prevent layout shifts
            try:
                if mid is not None:
                    record_event_and_pref(mid, title, "play_trailer", extra={"source": "carousel"})
            except Exception:
                pass

        elif action == "watchlist":
            is_in_watchlist = toggle_watchlist(mid, title)
            # Store state for React component to update UI instantly
            # Note: React component will update immediately without needing rerun
        elif action == "like":
            like_movie(mid, title, source="popular")
        elif action == "dislike":
            dislike_movie(mid, title, source="popular")


# Search functionality
def search_movies(query):
    """Search movies using TMDB API."""
    if not query or len(query) < 2:
        return []

    try:
        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={query}&language=en-US&page=1"
        resp = session.get(url, timeout=10)
        if resp.status_code == 200:
            results = resp.json().get("results", [])[:20]
            movies_list = []
            for m in results:
                title = m.get("title", "")
                details = fetch_movie_details(m["id"], movie_name=title)
                movies_list.append({"id": m["id"], "title": title, "details": details})
            return movies_list
    except Exception as e:
        print(f"[search_movies] Error: {e}")
    return []


# NAVBAR - Netflix Style
st.markdown(
    f"""
    <div class="netflix-navbar">
        <div class="netflix-logo">🎬 MoodieFlix</div>
        <div style="display:flex;align-items:center;gap:10px;flex:1;">
            <div id="navbar-actions" style="display:flex;gap:8px;">
                <!-- Streamlit buttons will be inserted just below -->
            </div>
            <div class="search-container"></div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Compact Amazon-style controls: Home/Watchlist | Genres dropdown | More
c_left, c_middle, c_right = st.columns([1, 2, 1])
with c_left:
    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("🏠 Home", key="nav_home"):
            st.session_state.show_search_results = False
            st.session_state.show_recommendations = False
            st.session_state["show_watchlist_page"] = False
            st.rerun()
    with c2:
        if st.button("🔖 Watchlist", key="nav_watchlist"):
            st.session_state["show_watchlist_page"] = True
            st.session_state.show_search_results = False
            # Clear any active global trailer when navigating to watchlist
            st.session_state["current_trailer_id"] = None
            st.session_state["current_trailer_details"] = {}
            st.session_state["trailer_source"] = None
            st.rerun()
with c_middle:
    # Mega-menu: multi-column genres grid using expander for stability in Streamlit
    with st.expander("Genres", expanded=False):
        gcol1, gcol2, gcol3, gcol4 = st.columns(4)
        genres_groups = [
            ["Action", "Thriller", "Adventure", "Crime"],
            ["Comedy", "Romance", "Drama", "Family"],
            ["Horror", "Mystery", "Sci-Fi", "Fantasy"],
            ["Animation", "Documentary", "Bollywood", "Hollywood"],
        ]
        def pick_genre(label):
            st.session_state.search_query = label
            try:
                token_map = {"Web Series": "webseries", "Top Rated": "top_rated",
                             "Bollywood": "bollywood", "Hollywood": "hollywood"}
                token = token_map.get(label, label)
                local_res = local_search(token.lower())
                api_res = search_movies(label)
                dedup = {}
                for lst in [local_res, api_res]:
                    for m in lst or []:
                        mid = m.get("id") or m.get("movie_id")
                        if mid and mid not in dedup:
                            dedup[mid] = m
                st.session_state.search_results = list(dedup.values())[:40]
                st.session_state.show_search_results = True
            except Exception:
                pass
        for idx, group in enumerate(genres_groups):
            col = [gcol1, gcol2, gcol3, gcol4][idx]
            with col:
                for label in group:
                    if st.button(label, key=f"genre_btn_{label}"):
                        pick_genre(label)
with c_right:
    try:
        pop = st.popover("⋮ More")
        with pop:
            if st.button("🔄 Refresh", key="nav_refresh"):
                ensure_popular_loaded(force=True)
                st.success("✅ Content refreshed!")
                st.rerun()
            if st.button("🧹 Clear Cache", key="nav_clear_cache"):
                cache.clear()
                #save_json(CACHE_FILE, cache)
                st.success("✅ Cache cleared!")
    except Exception:
        # Fallback if popover is unavailable: small expander
        with st.expander("⋮ More"):
            if st.button("🔄 Refresh", key="nav_refresh_exp"):
                ensure_popular_loaded(force=True)
                st.success("✅ Content refreshed!")
                st.rerun()
            if st.button("🧹 Clear Cache", key="nav_clear_cache_exp"):
                cache.clear()
                #save_json(CACHE_FILE, cache)
                st.success("✅ Cache cleared!")

# Watchlist close/top-level control
if st.session_state.get("show_watchlist_page"):
    if st.button("⬅ Close Watchlist", key="close_watchlist_top"):
        st.session_state["show_watchlist_page"] = False
        # Ensure any lingering global trailer is cleared when exiting watchlist
        st.session_state["current_trailer_id"] = None
        st.session_state["current_trailer_details"] = {}
        st.session_state["trailer_source"] = None
        st.rerun()

# Search Bar (more visible) with live search
col_search, col_btn = st.columns([4, 1])
with col_search:
    search_input = st.text_input(
        "Search movies...",
        value=st.session_state.search_query,
        placeholder="Search by title or genre (e.g., action, comedy)...",
        label_visibility="collapsed",
        key="search_input_widget"
    )
with col_btn:
    if st.button("🔍 Search", key="search_btn"):
        st.session_state.search_query = search_input
        if search_input:
            st.session_state.search_results = search_movies(search_input)
            st.session_state.show_search_results = True
        else:
            st.session_state.show_search_results = False

# Lightweight local search by title/genres to complement API and update live
def local_search(query):
    query = (query or "").strip().lower()
    if len(query) < 2:
        return []
    pool_keys = [
        "popular_general", "popular_flicks", "popular_comedy", "animation_movies",
        "fantasy_movies", "bollywood_movies", "hollywood_movies", "bollywood_classics",
        "webseries", "motivational", "india_trending", "horror_movies", "romance_movies",
        "documentaries", "top_rated", "coming_soon"
    ]
    seen = set()
    results = []
    for k in pool_keys:
        for m in st.session_state.get(k, []) or []:
            mid = m.get("id") or m.get("movie_id")
            if not mid or mid in seen:
                continue
            title = (m.get("title") or m.get("name") or "").lower()
            gen = (m.get("details", {}).get("genres") or "").lower()
            if query in title or query in gen:
                seen.add(mid)
                # ensure details present
                if not m.get("details"):
                    try:
                        m["details"] = fetch_movie_details(int(mid), movie_name=m.get("title") or m.get("name") or "")
                    except Exception:
                        m["details"] = {}
                results.append(m)
                if len(results) >= 30:
                    return results
    return results

# Live search update on typing
if search_input != st.session_state.search_query:
    st.session_state.search_query = search_input
    if search_input:
        local_res = local_search(search_input)
        api_res = search_movies(search_input)
        # Deduplicate by id (prefer local first for speed)
        dedup = {}
        for lst in [local_res, api_res]:
            for m in lst:
                mid = m.get("id") or m.get("movie_id")
                if mid and mid not in dedup:
                    dedup[mid] = m
        st.session_state.search_results = list(dedup.values())[:40]
        st.session_state.show_search_results = True
    else:
        st.session_state.show_search_results = False

# Global trailer player (persistent, avoids reruns/flicker)
active_global_id = st.session_state.get("current_trailer_id")
active_global_details = st.session_state.get("current_trailer_details", {}) or {}
trailer_source = st.session_state.get("trailer_source")
# Allow global trailer on watchlist only if it was initiated from watchlist
show_watchlist = st.session_state.get("show_watchlist_page")
if active_global_id and (not show_watchlist or trailer_source == "watchlist"):
    st.markdown('<div class="section-header">▶ Now Playing Trailer</div>', unsafe_allow_html=True)
    t_embed = active_global_details.get("trailerEmbed")
    t_url = active_global_details.get("trailer") or active_global_details.get("trailerUrl")
    iframe_src = ""
    if t_embed and "youtube" in t_embed:
        safe = t_embed.replace("www.youtube.com", "www.youtube-nocookie.com")
        sep = "?" if "?" not in safe else "&"
        iframe_src = safe + f"{sep}autoplay=1&rel=0"
    elif t_url and ("youtube" in t_url or "youtu.be" in t_url):
        yt = t_url.replace("watch?v=", "embed/").replace("www.youtube.com", "www.youtube-nocookie.com")
        iframe_src = yt + "?autoplay=1&rel=0"
    elif t_url:
        # Fallback to native player for non-YouTube links
        st.video(t_url)
    if iframe_src:
        st.markdown(
            f"""
            <iframe
              width="100%"
              height="540"
              src="{iframe_src}"
              frameborder="0"
              allow="autoplay; encrypted-media"
              allowfullscreen
              title="Trailer"
            ></iframe>
            """,
            unsafe_allow_html=True,
        )
    close_cols = st.columns([6,1])
    with close_cols[1]:
        if st.button("✖ Close Trailer", key="close_trailer_btn_global"):
            st.session_state["current_trailer_id"] = None
            st.session_state["current_trailer_details"] = {}
            st.session_state["trailer_source"] = None
    # Smooth scroll to trailer once when newly set
    if st.session_state.get("scroll_to_trailer"):
        st.session_state["scroll_to_trailer"] = False
        st.markdown(
            """
            <script>
              try {
                const headers = Array.from(document.querySelectorAll('.section-header'));
                const nowPlaying = headers.find(h => h.textContent.includes('Now Playing Trailer'));
                if (nowPlaying) {
                  nowPlaying.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
              } catch (e) {}
            </script>
            """,
            unsafe_allow_html=True,
        )

# Display search results
if st.session_state.show_search_results and st.session_state.search_results:
    st.markdown("---")
    st.markdown(f'<div class="section-header">🔍 Search Results for "{st.session_state.search_query}"</div>',
                unsafe_allow_html=True)
    render_carousel_react(st.session_state.search_results, "", key_prefix="search_results")

    if st.button("✖ Close Search Results"):
        st.session_state.show_search_results = False
        st.session_state.search_query = ""
        st.rerun()
    st.markdown("---")
elif st.session_state.show_search_results and not st.session_state.search_results:
    st.warning(f"No results found for '{st.session_state.search_query}'")
    if st.button("✖ Close"):
        st.session_state.show_search_results = False
        st.session_state.search_query = ""
        st.rerun()

# Watchlist Page (Amazon-style section)
if st.session_state.get("show_watchlist_page"):
    st.markdown('<div class="section-header">🔖 My Watchlist</div>', unsafe_allow_html=True)
    wl = st.session_state.watchlist or []
    if not wl:
        st.info("Watchlist is empty!")
    else:
        # Ensure details and posters
        enriched = []
        for w in wl:
            mid = int(w.get("id"))
            title = w.get("title")
            details = fetch_movie_details(mid, movie_name=title)
            enriched.append({"id": mid, "title": title, "details": details})

        cols = st.columns(5)
        for idx, item in enumerate(enriched):
            c = cols[idx % 5]
            with c:
                poster = item["details"].get("poster") or "https://via.placeholder.com/500x750?text=No+Image"
                st.image(poster, use_container_width=True)
                st.caption(item["title"])
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("▶", key=f"wl_play_{item['id']}"):
                        play_global_trailer(item["details"], title=item["title"], mid=item["id"], source="watchlist")
                with b2:
                    if st.button("💙", key=f"wl_like_{item['id']}"):
                        like_movie(item["id"], item["title"], source="watchlist")
                with b3:
                    if st.button("🗑️", key=f"wl_rm_{item['id']}"):
                        toggle_watchlist(item["id"], item["title"])
                        st.rerun()

        # Note: trailer playback is handled by the global trailer player above

# Main content - only show if not in search mode and not on watchlist page
if not st.session_state.show_search_results and not st.session_state.get("show_watchlist_page"):
    st.markdown('<div class="section-header">🎬 Discover Movies & Shows</div>', unsafe_allow_html=True)
    st.markdown("""<p style='text-align: center; font-size: 1.1rem; color: #999;'>
    Your personalized movie recommendation platform. Browse trending content, explore genres, and find your next favorite movie!
    </p>""", unsafe_allow_html=True)

    # Movie picker for recommendations
    st.markdown("---")
    if "selected_movie_name" not in st.session_state:
        st.session_state.selected_movie_name = movies["title"].iloc[0] if len(movies) > 0 else ""

    selected_movie_name = st.selectbox(
        "🎬 Get Personalized Recommendations - Pick a movie:",
        movies["title"].values,
        index=int(movies[movies["title"] == st.session_state.selected_movie_name].index[0])
        if st.session_state.selected_movie_name in movies["title"].values else 0,
        key="selected_movie_name_selectbox",
        placeholder="Type to search...",
    )

    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("✨ Show Recommendations"):
            st.session_state.show_recommendations = True
            st.rerun()
    with c2:
        if st.button("🙈 Hide Recommendations"):
            st.session_state.show_recommendations = False
            st.rerun()

    if st.session_state.show_recommendations:
        with st.spinner(f"Fetching recommendations for '{selected_movie_name}'..."):
            rec_ids, rec_titles, rec_details = recommend_content_based(selected_movie_name)
        rec_movies = [{"id": rec_ids[i], "title": rec_titles[i], "details": rec_details[i]} for i in
                      range(len(rec_ids))]
        render_carousel_react(rec_movies, f"🎬 Recommended Movies for '{selected_movie_name}'",
                              key_prefix="recommendations")

    st.markdown("---")

    # Load all categories
    ensure_popular_loaded(force=False)

    # Render all carousels
    categories_to_render = [
        ("india_trending", "🇮🇳 Top 10 Trending in India", 10, "india_trending"),
        ("popular_general", "🔥 Popular Movies (All Genres)", 20, "top"),
        ("coming_soon", "🎉 Coming Soon to Theaters", 20, "coming_soon"),
        ("top_rated", "⭐ Top Rated Movies of All Time", 20, "top_rated"),
        ("horror_movies", "👻 Horror Movies", 20, "horror"),
        ("romance_movies", "❤️ Romance Movies", 20, "romance"),
        ("popular_flicks", "💥 Action & Thriller Movies", 20, "thrill"),
        ("popular_comedy", "😂 Comedy Movies For You", 20, "comedy"),
        ("animation_movies", "🎨 Animation Movies", 20, "animation"),
        ("fantasy_movies", "🧙‍♂️ Fantasy Movies", 20, "fantasy"),
        ("documentaries", "📚 Documentaries & Real Stories", 20, "documentary"),
        ("bollywood_movies", "🎬 Trending Bollywood Movies", 20, "bollywood"),
        ("hollywood_movies", "🎬 Trending Hollywood Movies", 20, "hollywood"),
        ("bollywood_classics", "🎞️ Bollywood Classics", 20, "classics"),
        ("webseries", "🌐 Popular Web Series", 20, "webseries"),
        ("motivational", "💪 Motivational & Inspirational", 20, "motivational"),
    ]

    # Avoid duplicates across all sections on the page
    global_seen = set()
    for session_key, title, limit, key_prefix in categories_to_render:
        # Fetch a larger pool to compensate for cross-section dedupe so sections still fill up
        raw = safe_slice(session_key, limit * 8)
        filtered = []
        for m in raw:
            mid = m.get("id") or m.get("movie_id")
            if not mid or mid in global_seen:
                continue
            global_seen.add(mid)
            filtered.append(m)
            if len(filtered) >= limit:
                break
        if filtered:
            render_carousel_react(filtered, title, key_prefix)

st.markdown("---")
st.markdown("<p style='text-align: center; color: #666;'>🎬 MoodieFlix - Your Ultimate Movie Companion © 2025</p>",
            unsafe_allow_html=True)

if st.button("💾 Save Cache"):
    save_json(CACHE_FILE, cache)
if not st.session_state.get("_eval_done"):
    st.session_state["_eval_done"] = True
    # ================== QUICK EVALUATION (Precision@K & Hit Rate) ==================

    test_data = {
        # Title must match exactly what exists in movies.pkl
        "The Dark Knight": [
            "Batman Begins", "The Dark Knight Rises", "Batman Forever",
            "Batman", "Batman & Robin", "Batman Returns"
        ],
        "Harry Potter and the Philosopher's Stone": [
            "Harry Potter and the Chamber of Secrets",
            "Harry Potter and the Prisoner of Azkaban",
            "Harry Potter and the Goblet of Fire",
            "Harry Potter and the Order of the Phoenix",
            "Harry Potter and the Half-Blood Prince"
        ],
        "Inception": [
            "Memento", "Secret Window", "Abduction",
            "RED", "The Amazing Spider-Man"
        ],
        "The Lord of the Rings: The Return of the King": [
            "The Lord of the Rings: The Two Towers",
            "The Lord of the Rings: The Fellowship of the Ring",
            "The Hobbit: The Desolation of Smaug",
            "The Hobbit: An Unexpected Journey",
            "The Hobbit: The Battle of the Five Armies"
        ],
        "Toy Story": [
            "Toy Story 2", "Toy Story 3"
        ],
        "The Matrix": [
            "The Matrix Revolutions", "The Matrix Reloaded",
            "Hackers", "Transcendence"
        ],
        "The Avengers": [
            "Avengers: Age of Ultron", "Iron Man 3",
            "Captain America: Civil War", "Captain America: The First Avenger"
        ],
    }

    k = 10
    precision_scores = []
    hit_scores = []

    for movie, actual in test_data.items():
        try:
            # your project uses recommend_content_based
            _, rec_titles, _ = recommend_content_based(movie, top_k=k)
            recommended = rec_titles[:k]

            matches = [r for r in recommended if any(a.lower() in r.lower() or r.lower() in a.lower() for a in actual)]

            precision = len(matches) / min(k, len(recommended)) if recommended else 0
            hit = 1 if matches else 0

            precision_scores.append(precision)
            hit_scores.append(hit)

            print(f"  [{movie}] rec={recommended} | matches={matches} | P={precision:.2f} hit={hit}")

        except Exception as e:
            print(f"Error evaluating {movie}: {e}")

    avg_precision = sum(precision_scores) / len(precision_scores) if precision_scores else 0
    hit_rate = sum(hit_scores) / len(hit_scores) if hit_scores else 0

    print(f"\nPrecision@{k}: {avg_precision:.2f}")
    print(f"Hit Rate: {hit_rate:.2f}")

    # ==============================================================================