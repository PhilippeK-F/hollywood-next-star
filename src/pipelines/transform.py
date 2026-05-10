import pandas as pd
import numpy as np
import os

def transform_movies(df):
    df = df.copy()
    df = df[df["revenue"] > 1000000]
    df = df[df["year"].between(1950, 2025)]
    df["decade"] = (df["year"] // 10 * 10).astype(int)
    df["revenue_m"] = (df["revenue"] / 1e6).round(2)
    df["budget_m"]  = (df["budget"] / 1e6).round(2)
    df["is_francophone"] = df["original_language"].isin(["fr"])
    df["is_english"]     = df["original_language"].isin(["en"])
    df["roi_clean"] = df["roi"].clip(-1, 20)
    print("[transform] Films : " + str(len(df)) + " apres nettoyage")
    return df

def transform_tmdb(df):
    df = df.copy()
    df["role_clean"] = df["role"].apply(
        lambda x: "director" if "Direct" in str(x) else "actor"
    )
    df["popularity_norm"] = (
        (df["popularity"] - df["popularity"].min()) /
        (df["popularity"].max() - df["popularity"].min())
    ).round(3)
    df["has_details"] = df["nb_movies"].notna()
    print("[transform] TMDB : " + str(len(df)) + " talents")
    return df

def transform_scraping(df):
    df = df.copy()
    df["has_intro"]  = df["intro"].notna()
    df["has_awards"] = df["awards_wiki"].notna()
    df["born_clean"] = df["born"].str.extract(r"(\d{4})")[0]
    df["age"] = 2025 - pd.to_numeric(df["born_clean"], errors="coerce")
    print("[transform] Scraping : " + str(len(df)) + " biographies")
    return df

def build_star_scores(df_tmdb, df_wiki):
    merged = df_tmdb.merge(
        df_wiki[["name", "country", "role", "age", "has_awards",
                 "intro", "born_clean"]],
        on=["name"], how="left"
    )

    merged["score_popularite"]  = merged["popularity_norm"].fillna(0) * 3
    merged["score_filmographie"]= (merged["nb_movies"].fillna(0).clip(0,50) / 50) * 2
    merged["score_critique"]    = (merged["avg_vote"].fillna(0) / 10) * 3
    merged["score_awards"]      = merged["has_awards"].fillna(False).astype(int) * 2

    merged["score_final"] = (
        merged["score_popularite"]
        + merged["score_filmographie"]
        + merged["score_critique"]
        + merged["score_awards"]
    ).round(3)

    merged["score_final"] = (
        merged["score_final"] / merged["score_final"].max() * 10
    ).round(2)

    merged = merged.sort_values("score_final", ascending=False)
    print("[transform] Scores calcules pour " + str(len(merged)) + " talents")
    return merged

def run_transform():
    print("[transform] Chargement des donnees brutes...")

    df_movies, df_tmdb, df_wiki = None, None, None

    if os.path.exists("data/raw/kaggle/movies_clean_raw.csv"):
        df_movies = pd.read_csv("data/raw/kaggle/movies_clean_raw.csv")
        df_movies = transform_movies(df_movies)
        df_movies.to_csv("data/clean/movies_clean.csv", index=False)

    if os.path.exists("data/raw/tmdb/trending_people.csv"):
        df_tmdb = pd.read_csv("data/raw/tmdb/trending_people.csv")
        df_tmdb = transform_tmdb(df_tmdb)
        df_tmdb.to_csv("data/clean/tmdb_clean.csv", index=False)

    if os.path.exists("data/raw/scraping/wikipedia_bios.csv"):
        df_wiki = pd.read_csv("data/raw/scraping/wikipedia_bios.csv")
        df_wiki = transform_scraping(df_wiki)
        df_wiki.to_csv("data/clean/wiki_clean.csv", index=False)

    if df_tmdb is not None and df_wiki is not None:
        df_scores = build_star_scores(df_tmdb, df_wiki)
        df_scores.to_csv("data/clean/star_scores.csv", index=False)
        print("[transform] Fichier final -> data/clean/star_scores.csv")

    return df_movies, df_tmdb, df_wiki

if __name__ == "__main__":
    run_transform()
