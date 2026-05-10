import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from src.pipelines.extract_kaggle import extract_kaggle
from src.pipelines.extract_tmdb import extract_tmdb
from src.pipelines.extract_scraper import scrape_all
from src.pipelines.transform import run_transform
from src.ml.train import train
from src.ml.predict import predict

def main():
    print("=" * 50)
    print("HOLLYWOOD NEXT STAR — PIPELINE COMPLET")
    print("=" * 50)

    print("\n1. Kaggle datasets...")
    extract_kaggle()

    print("\n2. TMDb API...")
    extract_tmdb()

    print("\n3. Scraping Wikipedia...")
    scrape_all()

    print("\n4. Transformation...")
    run_transform()

    print("\n5. Entrainement ML...")
    train()

    print("\n6. Predictions...")
    predict()

    print("\n" + "=" * 50)
    print("PIPELINE TERMINE")
    print("Lance : streamlit run dashboard/app.py")
    print("=" * 50)

if __name__ == "__main__":
    main()
