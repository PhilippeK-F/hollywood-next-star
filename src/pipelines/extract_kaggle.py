import os
import pandas as pd
import zipfile
from dotenv import load_dotenv

load_dotenv()

def download_datasets():
    os.environ["KAGGLE_USERNAME"] = os.getenv("KAGGLE_USERNAME", "")
    os.environ["KAGGLE_KEY"]      = os.getenv("KAGGLE_KEY", "")

    import kaggle

    datasets = [
        ("rounakbanik/the-movies-dataset",          "data/raw/kaggle"),
        ("unanimad/the-oscar-award",                "data/raw/kaggle"),
        ("thedevastator/imdb-movie-ratings-dataset","data/raw/kaggle"),
    ]

    for dataset, path in datasets:
        print("[kaggle] Telechargement : " + dataset + "...")
        try:
            kaggle.api.dataset_download_files(dataset, path=path, unzip=True)
            print("[kaggle] OK -> " + path)
        except Exception as e:
            print("[kaggle] Erreur : " + str(e))

def load_movies():
    path = "data/raw/kaggle/movies_metadata.csv"
    if not os.path.exists(path):
        print("[kaggle] Dataset non trouve. Lance download_datasets() d abord.")
        return None
    df = pd.read_csv(path, low_memory=False)
    df = df[["title", "release_date", "revenue", "budget",
              "vote_average", "vote_count", "genres",
              "original_language", "production_countries"]]
    df = df[df["revenue"].notna() & (df["revenue"] != 0)]
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df["year"]   = df["release_date"].dt.year
    df["decade"] = (df["year"] // 10 * 10).astype("Int64")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df["budget"]  = pd.to_numeric(df["budget"],  errors="coerce")
    df["roi"]     = ((df["revenue"] - df["budget"]) / df["budget"].replace(0, 1)).round(3)
    df = df[df["year"].between(1950, 2025)]
    df = df.dropna(subset=["year", "revenue"])
    print("[kaggle] " + str(len(df)) + " films charges (1950-2025)")
    return df

def load_oscars():
    path = "data/raw/kaggle/the_oscar_award.csv"
    if not os.path.exists(path):
        print("[kaggle] Dataset Oscars non trouve.")
        return None
    df = pd.read_csv(path)
    df.columns = [c.lower().strip() for c in df.columns]
    df = df[df["winner"] == True]
    print("[kaggle] " + str(len(df)) + " victoires aux Oscars chargees")
    return df

def extract_kaggle():
    print("[extract_kaggle] Chargement des datasets...")
    df_movies = load_movies()
    df_oscars = load_oscars()
    if df_movies is not None:
        df_movies.to_csv("data/raw/kaggle/movies_clean_raw.csv", index=False)
    if df_oscars is not None:
        df_oscars.to_csv("data/raw/kaggle/oscars_clean_raw.csv", index=False)
    return df_movies, df_oscars

if __name__ == "__main__":
    extract_kaggle()
