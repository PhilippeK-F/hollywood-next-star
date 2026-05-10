# Hollywood Next Star

Prédiction des prochaines grandes célébrités à Hollywood et en France,
basée sur l'analyse de 70 ans de données cinématographiques.

---

## Concept

Qui sera la prochaine grande star ? Ce projet croise trois sources de données
réelles pour identifier les talents les plus susceptibles de dominer le cinéma
dans les années à venir — aux USA et en France.

---

## Sources de données

- **Kaggle — The Movies Dataset** : 7 289 films de 1950 à 2024 avec recettes,
  budgets, notes et genres
- **API TMDb** : 99 talents tendance en temps réel, popularité, filmographie,
  notes critiques
- **Wikipedia** : 28 biographies scrapées — âge, récompenses, parcours pour
  les talents USA et France sélectionnés

---

## Ce que le modèle analyse

Pour chaque talent, le pipeline calcule un score prédictif sur 10 à partir de :
- Popularité TMDb normalisée (tendances hebdomadaires mondiales)
- Nombre de films au crédit
- Note moyenne des films
- Palmarès et récompenses (Oscars, César, Cannes)

---

## Résultats

### USA / International
Les trois talents montants identifiés parmi les stars de moins de 50 ans :

1. **Margot Robbie** (35 ans) — 10/10
   Barbie 1.4 Md$ + profil polyvalent + production via LuckyChap

2. **Ryan Gosling** (45 ans) — 9.83/10
   Barbie + The Fall Guy + reconnaissance critique tardive

3. **Zendaya** (29 ans) — 8.97/10
   Dune + Challengers + influence sociale massive — le profil le plus solide
   de sa génération pour une carrière longue

### France
Le palmarès français reflète la dualité du cinéma hexagonal :

1. **Omar Sy** (47 ans) — 6.54/10
   Seul acteur français avec une vraie carrière internationale (Lupin Netflix,
   X-Men). Le plus populaire mondialement.

2. **Vincent Lindon** (66 ans) — 6.44/10
   Référence critique absolue. César du meilleur acteur, Palme d'Or à Cannes.
   Score élevé grâce au palmarès.

3. **Léa Seydoux** (40 ans) — 6.42/10
   Bond + Cannes + carrière internationale. La plus visible à l'étranger
   parmi les actrices françaises.

4. **Nicolas Bedos** (46 ans) — 6.42/10
   La Belle Époque + popularité grand public + adaptations en cours.

5. **Marion Cotillard** (50 ans) — 6.15/10
   Oscar + Hollywood + Cannes. Carrière déjà au sommet mais toujours active.

---

## Ce qu'on peut affirmer

Zendaya est le profil le plus solide parmi les talents montants côté USA.
Elle combine franchise majeure, reconnaissance critique et la popularité TMDb
la plus élevée de sa génération à 29 ans.

Côté France, Omar Sy domine car il est le seul acteur français avec une vraie
présence internationale mesurable par les outils de données. Les réalisatrices
Audrey Diwan et Julia Ducournau ont des scores plus faibles dans ce modèle,
mais leur impact critique est sous-estimé — deux Palmes d'Or en trois ans,
c'est un signal que les données de popularité ne capturent pas bien.

---

## Limites du modèle

Le modèle favorise la popularité TMDb et le volume de films, ce qui avantage
les stars de franchises US. Il sous-évalue les talents d'auteur dont la carrière
se mesure aux festivals plutôt qu'au box office. C'est une limite connue et
assumée — un modèle parfait nécessiterait des données de presse, de streaming
et de réseaux sociaux en temps réel.

Timothée Chalamet serait probablement numéro 1 côté USA avec des données
complètes — son nom avec accent ne matche pas parfaitement dans notre dataset.

---

## Stack technique

Python · pandas · scikit-learn (Random Forest) · Streamlit · Plotly ·
TMDb API · Kaggle · BeautifulSoup · Docker

---

## Architecture

    src/pipelines/
        extract_kaggle.py    Chargement des datasets Kaggle (7 289 films)
        extract_tmdb.py      API TMDb — 99 talents tendance + franchises
        extract_scraper.py   Scraping Wikipedia — 28 biographies
        transform.py         Nettoyage, features, scores composites
        run_pipeline.py      Orchestration ETL

    src/ml/
        train.py             Entraînement Random Forest (R2 cross-val)
        predict.py           Scoring + filtres USA / France

    dashboard/
        app.py               Dashboard Streamlit — 4 onglets

    data/
        raw/                 Données brutes (non versionnées)
        clean/               Données traitées (non versionnées)

---

## Lancement rapide

    pip install -r requirements.txt
    python run.py
    streamlit run dashboard/app.py

## Avec Docker

    docker compose up --build

## Variables d'environnement (.env)

    TMDB_API_KEY=ta_cle_tmdb
    KAGGLE_USERNAME=ton_username
    KAGGLE_KEY=ta_cle_kaggle

---

## Auteur

Philippe Kirstetter-Fender

Data Engineer passionné par la data et le cinéma.
Profil hybride : compétences techniques (Python, ML, pipelines de données)
et expérience en production vidéo.