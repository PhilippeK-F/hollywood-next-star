import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Hollywood Next Star", page_icon="🎬", layout="wide")

@st.cache_data
def load_data():
    data = {}
    files = {
        "scores":   "data/clean/star_scores.csv",
        "movies":   "data/clean/movies_clean.csv",
        "tmdb":     "data/clean/tmdb_clean.csv",
        "wiki":     "data/clean/wiki_clean.csv",
        "predict":  "data/clean/predictions.csv",
        "pred_usa": "data/clean/predictions_usa.csv",
        "pred_fr":  "data/clean/predictions_france.csv",
    }
    for key, path in files.items():
        data[key] = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame()
    return data

st.title("Hollywood Next Star")
st.caption("Analyse de 70 ans de cinéma — Qui sera la prochaine grande star ?")
st.markdown("""
Ce dashboard analyse les données de popularité TMDb, les biographies Wikipedia
et plus de 7 000 films pour identifier les talents les plus susceptibles de dominer
le cinéma dans les prochaines années. Le modèle combine popularité actuelle,
filmographie, notes critiques et palmarès pour calculer un score prédictif sur 10.
""")

data = load_data()

if data["scores"].empty:
    st.warning("Lance d'abord : python run.py")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs([
    "Prédictions", "Top tendances", "Analyse box office", "Données brutes"
])

with tab1:
    st.subheader("Prochaines grandes stars — Modèle ML")
    st.caption("Score calculé à partir de la popularité TMDb, du nombre de films, des notes critiques et des récompenses.")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### USA / International")
        st.caption("Talents identifiés parmi les stars en vue sur TMDb, filtrés par âge et pertinence.")
        df_usa = data["pred_usa"]
        if not df_usa.empty:
            fig1 = px.bar(
                df_usa.head(10).sort_values("score_predicted"),
                x="score_predicted", y="name", orientation="h",
                color="score_predicted",
                color_continuous_scale="teal",
                range_color=[5, 10],
                labels={"score_predicted": "Score prédictif /10", "name": ""}
            )
            fig1.update_layout(coloraxis_showscale=False, plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig1, use_container_width=True)
            cols_dispo = [c for c in ["name","score_predicted","role","age"] if c in df_usa.columns]
            st.dataframe(df_usa[cols_dispo].head(10), hide_index=True, use_container_width=True)

    with col2:
        st.markdown("#### France")
        st.caption("Talents français sélectionnés depuis Wikipedia et enrichis avec les données critiques et palmarès.")
        df_fr = data["pred_fr"]
        if not df_fr.empty:
            fig2 = px.bar(
                df_fr.head(10).sort_values("score_predicted"),
                x="score_predicted", y="name", orientation="h",
                color="score_predicted",
                color_continuous_scale="sunset",
                range_color=[2, 8],
                labels={"score_predicted": "Score prédictif /10", "name": ""}
            )
            fig2.update_layout(coloraxis_showscale=False, plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig2, use_container_width=True)
            cols_dispo = [c for c in ["name","score_predicted","role","age"] if c in df_fr.columns]
            st.dataframe(df_fr[cols_dispo].head(10), hide_index=True, use_container_width=True)

with tab2:
    st.subheader("Talents les plus en vue en 2025 — source TMDb")
    st.caption("Données extraites depuis l'API TMDb. La popularité est calculée sur la base des recherches et vues récentes.")
    df_tmdb = data["tmdb"]
    if not df_tmdb.empty:
        col3, col4 = st.columns(2)
        with col3:
            fig3 = px.scatter(
                df_tmdb.dropna(subset=["popularity","avg_vote"]),
                x="popularity", y="avg_vote",
                hover_name="name",
                color="role_clean" if "role_clean" in df_tmdb.columns else "role",
                size="popularity",
                color_discrete_map={"actor": "#2196F3", "director": "#FF5722"},
                labels={"popularity":"Popularité TMDb","avg_vote":"Note moyenne","role_clean":"Rôle"}
            )
            fig3.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig3, use_container_width=True)
        with col4:
            top_pop = df_tmdb.sort_values("popularity", ascending=False).head(15)
            fig4 = px.bar(
                top_pop, x="popularity", y="name", orientation="h",
                color="popularity",
                color_continuous_scale="plasma",
                labels={"popularity": "Popularité", "name": ""}
            )
            fig4.update_layout(
                coloraxis_showscale=False,
                yaxis={"categoryorder":"total ascending"},
                plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.subheader("Évolution du box office mondial — 1950 à 2024")
    st.caption("Source : dataset Kaggle The Movies Dataset (7 000+ films). Recettes en millions de dollars.")
    df_movies = data["movies"]
    if not df_movies.empty and "decade" in df_movies.columns:
        decade_stats = df_movies.groupby("decade").agg(
            revenue_moyen=("revenue_m","mean"),
            nb_films=("title","count"),
            roi_moyen=("roi_clean","mean")
        ).reset_index()
        col5, col6 = st.columns(2)
        with col5:
            fig5 = px.bar(
                decade_stats, x="decade", y="revenue_moyen",
                color="revenue_moyen",
                color_continuous_scale="mint",
                labels={"decade":"Décennie","revenue_moyen":"Recette moyenne (M$)"},
                title="Recette moyenne par décennie"
            )
            fig5.update_layout(coloraxis_showscale=False, plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig5, use_container_width=True)
        with col6:
            fig6 = px.line(
                decade_stats, x="decade", y="nb_films",
                markers=True,
                color_discrete_sequence=["#7C4DFF"],
                labels={"decade":"Décennie","nb_films":"Nombre de films"},
                title="Volume de production par décennie"
            )
            fig6.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig6, use_container_width=True)

        st.subheader("Top 20 films les plus rentables")
        st.caption("Films classés par recettes brutes mondiales.")
        top_films = df_movies.sort_values("revenue_m", ascending=False).head(20)
        cols_films = ["title","year","revenue_m","budget_m","roi_clean","vote_average"]
        cols_dispo = [c for c in cols_films if c in top_films.columns]
        st.dataframe(top_films[cols_dispo], hide_index=True, use_container_width=True)

with tab4:
    st.subheader("Données brutes — Scores complets")
    st.caption("Tous les talents analysés avec leurs scores bruts. Filtrez par rôle ou score minimum.")
    df_scores = data["scores"]
    if not df_scores.empty:
        col7, col8 = st.columns([1, 3])
        with col7:
            filtre_role = st.selectbox("Rôle", ["Tous", "actor", "director"])
            filtre_score = st.slider("Score minimum", 0.0, 10.0, 0.0)
        with col8:
            df_view = df_scores.copy()
            if filtre_role != "Tous" and "role_clean" in df_view.columns:
                df_view = df_view[df_view["role_clean"] == filtre_role]
            df_view = df_view[df_view["score_final"] >= filtre_score]
            st.dataframe(
                df_view.sort_values("score_final", ascending=False),
                hide_index=True,
                use_container_width=True
            )