import os
import requests
import pandas as pd
from dotenv import load_dotenv
import time

load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
BASE_URL = "https://api.themoviedb.org/3"

def get_trending_people(pages=5):
    people = []
    for page in range(1, pages + 1):
        url = BASE_URL + "/trending/person/week"
        params = {"api_key": API_KEY, "language": "fr-FR", "page": page}
        try:
            r = requests.get(url, params=params, timeout=10)
            data = r.json()
            for p in data.get("results", []):
                people.append({
                    "tmdb_id":      p.get("id"),
                    "name":         p.get("name"),
                    "role":         p.get("known_for_department", "Acting"),
                    "popularity":   p.get("popularity"),
                    "gender":       p.get("gender"),
                    "known_for":    ", ".join([k.get("title", k.get("name","")) for k in p.get("known_for", [])]),
                })
            time.sleep(0.3)
        except Exception as e:
            print("[tmdb] Erreur page " + str(page) + " : " + str(e))
    print("[tmdb] " + str(len(people)) + " talents tendance recuperes")
    return pd.DataFrame(people)

def get_person_details(tmdb_id):
    url = BASE_URL + "/person/" + str(tmdb_id)
    params = {
        "api_key":            API_KEY,
        "language":           "fr-FR",
        "append_to_response": "movie_credits,external_ids"
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        data = r.json()
        credits = data.get("movie_credits", {})
        movies  = credits.get("cast", []) + credits.get("crew", [])
        movies_sorted = sorted(movies, key=lambda x: x.get("vote_count", 0), reverse=True)
        top_movies = movies_sorted[:5]
        return {
            "birthday":        data.get("birthday"),
            "place_of_birth":  data.get("place_of_birth"),
            "biography":       data.get("biography", "")[:200],
            "nb_movies":       len(movies),
            "top_movies":      ", ".join([m.get("title", m.get("name","")) for m in top_movies]),
            "avg_vote":        round(sum([m.get("vote_average", 0) for m in top_movies]) / max(len(top_movies), 1), 2),
            "imdb_id":         data.get("external_ids", {}).get("imdb_id", ""),
        }
    except Exception as e:
        print("[tmdb] Erreur details " + str(tmdb_id) + " : " + str(e))
        return {}

def get_upcoming_franchises():
    franchises = []
    collections = [
        ("Dune",              10138),
        ("Marvel Universe",   420),
        ("Star Wars",         10),
        ("Fast and Furious",  9485),
        ("Mission Impossible",87359),
        ("Avatar",            404609),
    ]
    for name, collection_id in collections:
        url = BASE_URL + "/collection/" + str(collection_id)
        params = {"api_key": API_KEY, "language": "fr-FR"}
        try:
            r = requests.get(url, params=params, timeout=10)
            data = r.json()
            parts = data.get("parts", [])
            upcoming = [p for p in parts if p.get("release_date", "9999") > "2024"]
            for u in upcoming:
                franchises.append({
                    "franchise":     name,
                    "movie":         u.get("title"),
                    "release_date":  u.get("release_date"),
                    "vote_average":  u.get("vote_average"),
                })
            time.sleep(0.3)
        except Exception as e:
            print("[tmdb] Erreur franchise " + name + " : " + str(e))

    print("[tmdb] " + str(len(franchises)) + " films de franchise a venir")
    return pd.DataFrame(franchises) if franchises else pd.DataFrame()

def extract_tmdb():
    print("[extract_tmdb] Recuperation des talents tendance...")
    df_people = get_trending_people(pages=5)

    print("[extract_tmdb] Recuperation des details...")
    details_list = []
    for _, row in df_people.iterrows():
        details = get_person_details(row["tmdb_id"])
        details["tmdb_id"] = row["tmdb_id"]
        details_list.append(details)
        time.sleep(0.25)

    df_details = pd.DataFrame(details_list)
    df_merged  = df_people.merge(df_details, on="tmdb_id", how="left")

    print("[extract_tmdb] Recuperation des franchises...")
    df_franchises = get_upcoming_franchises()

    os.makedirs("data/raw/tmdb", exist_ok=True)
    df_merged.to_csv("data/raw/tmdb/trending_people.csv", index=False)
    if not df_franchises.empty:
        df_franchises.to_csv("data/raw/tmdb/upcoming_franchises.csv", index=False)

    print("[extract_tmdb] Talents : " + str(len(df_merged)))
    print("[extract_tmdb] Franchises : " + str(len(df_franchises)))
    return df_merged, df_franchises

if __name__ == "__main__":
    extract_tmdb()
