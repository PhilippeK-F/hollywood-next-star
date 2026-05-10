import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
import joblib
import os

def train():
    print("[train] Chargement des donnees...")
    df = pd.read_csv("data/clean/star_scores.csv")

    features = ["popularity_norm", "nb_movies", "avg_vote", "score_awards"]
    df_model = df[features + ["score_final"]].dropna()
    df_model = df_model[df_model["score_final"] > 0]

    # On normalise le target pour eviter les valeurs extremes
    df_model["score_final_norm"] = (
        (df_model["score_final"] - df_model["score_final"].min()) /
        (df_model["score_final"].max() - df_model["score_final"].min())
    )

    X = df_model[features]
    y = df_model["score_final_norm"]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print("[train] Entrainement Random Forest...")
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=4,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_scaled, y)

    scores = cross_val_score(model, X_scaled, y, cv=3, scoring="r2")
    print("[train] Score R2 cross-validation : " + str(round(scores.mean(), 3)))

    os.makedirs("models", exist_ok=True)
    joblib.dump({
        "model":    model,
        "scaler":   scaler,
        "features": features
    }, "models/hollywood_model.pkl")
    print("[train] Modele sauvegarde -> models/hollywood_model.pkl")

    importances = pd.Series(model.feature_importances_, index=features)
    print("\n[train] Importance des features :")
    for feat, imp in importances.sort_values(ascending=False).items():
        print("  " + feat + " : " + str(round(imp * 100, 1)) + "%")

    return model, scaler

if __name__ == "__main__":
    train()
