import streamlit as st
import pandas as pd
import requests

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Film Discovery Platform", layout="wide")
st.title("🎬 Film Discovery Platform")


# =========================
# TMDB CONFIG
# =========================
TMDB_API_KEY = "9170668d5aa4428b42e41a1518c75f4b"
POSTER_BASE = "https://image.tmdb.org/t/p/w500"

LANGUAGE_MAP = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam"
}

# =========================
# LOAD DATA
# =========================
@st.cache_data
def load_data():
    return pd.read_csv("data/ALL_MOVIES.csv")

movies = load_data()

# =========================
# SESSION STATE
# =========================
if "view" not in st.session_state:
    st.session_state.view = "HOME"

if "selected_lang" not in st.session_state:
    st.session_state.selected_lang = None

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None

# =========================
# TMDB HELPERS
# =========================
def get_poster(path):
    if pd.isna(path):
        return "https://via.placeholder.com/300x450?text=No+Image"
    return POSTER_BASE + path


def get_trailer(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos"
        r = requests.get(url, params={"api_key": TMDB_API_KEY}, timeout=10)
        data = r.json()

        for v in data.get("results", []):
            if v["site"] == "YouTube" and v["type"] == "Trailer":
                return f"https://www.youtube.com/watch?v={v['key']}"
    except:
        pass
    return None


def open_details(movie):
    st.session_state.view = "DETAILS"
    st.session_state.selected_movie = movie
    st.rerun()

# =========================
# HEADER
# =========================
st.title("🎬 Film Discovery Platform")
st.caption("Search • Explore by Language • Watch Trailers • OTT Links")

# =========================
# SEARCH BAR + BUTTON
# =========================
col1, col2 = st.columns([5, 1])
with col1:
    search = st.text_input("🔍 Search for a movie")
with col2:
    search_btn = st.button("Search")

# =========================
# SEARCH RESULTS VIEW
# =========================
if search_btn and search.strip():
    st.subheader(f"🔎 Search Results for '{search}'")

    results = movies[movies["title"].str.contains(search, case=False, na=False)]

    if results.empty:
        st.warning("No movies found")
    else:
        cols = st.columns(6)
        for i, (_, movie) in enumerate(results.iterrows()):
            with cols[i % 6]:
                st.image(get_poster(movie["poster_path"]), use_container_width=True)
                st.caption(movie["title"])
                
                if st.button("More Info", key=f"search_{movie['id']}"):
                    open_details(movie)

    st.stop()   # 🔴 VERY IMPORTANT

# =========================
# HOME – TRENDING & TOP RATED
# =========================
if st.session_state.view == "HOME":

    st.subheader("🔥 Trending Now")
    trending = movies.sort_values(
        by="popularity", ascending=False
    ).head(12) if "popularity" in movies.columns else movies.sample(12)

    cols = st.columns(6)
    for i, (_, m) in enumerate(trending.iterrows()):
        with cols[i % 6]:
            st.image(get_poster(m["poster_path"]), use_container_width=True)
            st.caption(m["title"])
            if st.button("More Info", key=f"trend_{m['id']}"):
                open_details(m)

    st.subheader("⭐ Top Rated")
    top_rated = movies.sort_values(
        by="vote_average", ascending=False
    ).head(12) if "vote_average" in movies.columns else movies.sample(12)

    cols = st.columns(6)
    for i, (_, m) in enumerate(top_rated.iterrows()):
        with cols[i % 6]:
            st.image(get_poster(m["poster_path"]), use_container_width=True)
            st.caption(m["title"])
            if st.button("More Info", key=f"top_{m['id']}"):
                open_details(m)

# =========================
# HOME – LANGUAGE ROWS
# =========================
if st.session_state.view == "HOME":

    for lang_code, lang_name in LANGUAGE_MAP.items():

        lang_movies = movies[movies["original_language"] == lang_code]
        if lang_movies.empty:
            continue

        col1, col2 = st.columns([6, 1])
        with col1:
            st.subheader(lang_name)
        with col2:
            if st.button("View All ➜", key=f"view_{lang_code}"):
                st.session_state.view = "LANG"
                st.session_state.selected_lang = lang_code
                st.rerun()

        cols = st.columns(6)
        for i, (_, movie) in enumerate(lang_movies.head(12).iterrows()):
            with cols[i % 6]:
                st.image(get_poster(movie["poster_path"]), use_container_width=True)
                st.caption(movie["title"])
                if st.button("More Info", key=f"info_{movie['id']}"):
                    open_details(movie)

# =========================
# LANGUAGE FULL VIEW
# =========================
elif st.session_state.view == "LANG":

    lang_code = st.session_state.selected_lang
    lang_name = LANGUAGE_MAP.get(lang_code, lang_code)

    if st.button("⬅ Back"):
        st.session_state.view = "HOME"
        st.rerun()

    st.header(f"{lang_name} Movies")

    lang_movies = movies[movies["original_language"] == lang_code]

    cols = st.columns(5)
    for i, (_, movie) in enumerate(lang_movies.iterrows()):
        with cols[i % 5]:
            st.image(get_poster(movie["poster_path"]), use_container_width=True)
            st.caption(movie["title"])
            if st.button("More Info", key=f"lang_{movie['id']}"):
                open_details(movie)

# =========================
# DETAILS PAGE
# =========================
elif st.session_state.view == "DETAILS":

    m = st.session_state.selected_movie

    if st.button("⬅ Back"):
        st.session_state.view = "HOME"
        st.rerun()

    col1, col2 = st.columns([1, 2])
    with col1:
        st.image(get_poster(m["poster_path"]), use_container_width=True)

    with col2:
        st.header(m["title"])
        st.write(m.get("overview", "No overview available"))

        lang = LANGUAGE_MAP.get(m["original_language"], m["original_language"])
        st.caption(f"🌍 Language: {lang}")

        if st.button("▶ Play Trailer"):
            t = get_trailer(m["id"])
            if t:
                st.video(t)
            else:
                st.warning("Trailer not available")

# =========================
# FOOTER
# =========================
st.markdown("---")
st.caption("Trailers via TMDB • Netflix-style UI • Educational project")
