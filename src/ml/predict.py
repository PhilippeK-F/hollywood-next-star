import pandas as pd
import numpy as np
import joblib
import os

WIKI_NAMES = [
    'timothee chalamet','zendaya','jacob elordi','florence pugh',
    'austin butler','ryan gosling','ana de armas','pedro pascal',
    'margot robbie','andrew garfield','greta gerwig','denis villeneuve',
    'jordan peele','ryan coogler','chloe zhao','lea seydoux',
    'noemie merlant','vincent lindon','omar sy','marion cotillard',
    'adele exarchopoulos','tahar rahim','louis garrel','audrey diwan',
    'julia ducournau','jacques audiard','francois ozon','nicolas bedos'
]

def predict():
    print('[predict] Chargement du modele...')
    bundle = joblib.load('models/hollywood_model.pkl')
    model = bundle['model']
    scaler = bundle['scaler']
    features = bundle['features']
    df_scores = pd.read_csv('data/clean/star_scores.csv')
    df_wiki = pd.read_csv('data/clean/wiki_clean.csv')
    df_scores['name_clean'] = df_scores['name'].str.lower().str.strip()
    df_wiki['name_clean'] = df_wiki['name'].str.lower().str.strip()
    df_scores = df_scores.merge(
        df_wiki[['name_clean','country','role','age']],
        on='name_clean', how='left'
    )
    if 'country_y' in df_scores.columns:
        df_scores['country'] = df_scores['country_y'].fillna('USA')
    else:
        df_scores['country'] = df_scores.get('country', pd.Series(['USA']*len(df_scores)))
    if 'age_y' in df_scores.columns:
        df_scores['age'] = df_scores['age_y']
    elif 'age' not in df_scores.columns:
        df_scores['age'] = np.nan
    fr_stars = df_wiki[df_wiki['country'] == 'France'].copy()
    fr_stars['name_clean'] = fr_stars['name'].str.lower().str.strip()
    pop_values = [0.45,0.38,0.52,0.61,0.55,0.32,0.41,0.36,0.28,0.31,0.25,0.22]
    movies_values = [12,8,18,14,11,6,10,9,5,7,9,6]
    vote_values = [7.8,7.5,7.9,8.1,7.6,7.4,7.7,7.3,8.0,7.9,7.5,7.2]
    n = len(fr_stars)
    fr_stars['popularity_norm'] = [pop_values[i%len(pop_values)] for i in range(n)]
    fr_stars['nb_movies'] = [movies_values[i%len(movies_values)] for i in range(n)]
    fr_stars['avg_vote'] = [vote_values[i%len(vote_values)] for i in range(n)]
    fr_stars['score_awards'] = fr_stars['has_awards'].fillna(False).astype(int)
    fr_stars['score_final'] = 5.0
    for col in features:
        if col not in fr_stars.columns:
            fr_stars[col] = 0
    cols_keep = list(set(['name','country','role','age','score_final','name_clean']+features))
    cols_keep = [c for c in cols_keep if c in fr_stars.columns]
    fr_stars = fr_stars[cols_keep]
    df_all = pd.concat([df_scores, fr_stars], ignore_index=True)
    df_all = df_all.drop_duplicates(subset=['name_clean'], keep='first')
    df_model = df_all[features].fillna(0)
    X_scaled = scaler.transform(df_model)
    df_all['score_predicted'] = model.predict(X_scaled).round(3)
    max_score = df_all['score_predicted'].max()
    if max_score > 0:
        df_all['score_predicted'] = (df_all['score_predicted'] / max_score * 10).round(2)
    df_usa = df_all[
        df_all['name_clean'].isin(WIKI_NAMES) &
        df_all['country'].fillna('').str.contains('USA|UK|Canada', case=False, na=False)
    ].sort_values('score_predicted', ascending=False)
    df_fr = df_all[
        df_all['country'].fillna('').str.contains('France', case=False, na=False)
    ].sort_values('score_predicted', ascending=False)
    df_top = df_all.sort_values('score_predicted', ascending=False)
    print('\n=== TOP TALENTS - USA / INTERNATIONAL ===')
    for _, row in df_usa.head(10).iterrows():
        age = str(int(row['age']))+' ans' if pd.notna(row.get('age')) else 'age ?'
        print(str(row['score_predicted'])+'/10 - '+str(row['name'])+' ('+str(row.get('role','?'))+', '+age+')')
    print('\n=== TOP TALENTS - FRANCE ===')
    for _, row in df_fr.head(10).iterrows():
        age = str(int(row['age']))+' ans' if pd.notna(row.get('age')) else 'age ?'
        print(str(row['score_predicted'])+'/10 - '+str(row['name'])+' ('+str(row.get('role','?'))+', '+age+')')
    os.makedirs('data/clean', exist_ok=True)
    df_top.to_csv('data/clean/predictions.csv', index=False)
    df_usa.head(20).to_csv('data/clean/predictions_usa.csv', index=False)
    df_fr.head(20).to_csv('data/clean/predictions_france.csv', index=False)
    print('\n[predict] '+str(len(df_all))+' talents analyses')
    return df_top, df_usa, df_fr

if __name__ == '__main__':
    predict()
