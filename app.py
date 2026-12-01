
import streamlit as st
import asyncio
from uuid import uuid4
from urllib.request import urlopen

from data_utils import load_data
from viz import filter_data, create_figures, REGIONS
from agent import run_agent


# ==========================================================
# 1. Configuration de la page
# ==========================================================

st.set_page_config(
    page_title="Video Game Sales Analytics",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 Video Game Sales Analytics")

df = load_data()


# ==========================================================
# 2. Initialisation de la mémoire du chat
# ==========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())


# ==========================================================
# 3. Filtres interactifs
# ==========================================================

st.sidebar.header("Filtres du dashboard")

region = st.sidebar.selectbox(
    "Région",
    options=list(REGIONS.keys()),
    format_func=lambda x: REGIONS[x]
)

annee_min = int(df["Year"].min())
annee_max = int(df["Year"].max())

annees = st.sidebar.slider(
    "Période de sortie",
    min_value=annee_min,
    max_value=annee_max,
    value=(annee_min, annee_max)
)

genres = st.sidebar.multiselect(
    "Genres",
    sorted(df["Genre"].dropna().unique())
)

plateformes = st.sidebar.multiselect(
    "Plateformes",
    sorted(df["Platform"].dropna().unique())
)

editeurs = st.sidebar.multiselect(
    "Éditeurs",
    sorted(df["Publisher"].dropna().unique())
)

top_n = st.sidebar.slider(
    "Nombre de résultats",
    min_value=3,
    max_value=30,
    value=10
)

# Conservation des années inconnues si toute
# la période disponible est sélectionnée

periode = (
    None
    if annees == (annee_min, annee_max)
    else annees
)

df_filtre = filter_data(
    df,
    annees=periode,
    genres=genres,
    plateformes=plateformes,
    editeurs=editeurs
)


# ==========================================================
# 4. Création des deux onglets
# ==========================================================

tab_dashboard, tab_chat = st.tabs([
    "📊 Dashboard",
    "🤖 Assistant IA"
])


# ==========================================================
# 5. Dashboard interactif
# ==========================================================

with tab_dashboard:

    st.subheader("Analyse des ventes de jeux vidéo")

    if df_filtre.empty:

        st.warning(
            "Aucune donnée ne correspond aux filtres."
        )

    else:

        # Indicateurs clés

        colonne = region

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)

        kpi1.metric(
            "Ventes (millions)",
            round(df_filtre[colonne].sum(), 2)
        )

        kpi2.metric(
            "Titres distincts",
            df_filtre["Name"].nunique()
        )

        kpi3.metric(
            "Nombre de plateformes",
            df_filtre["Platform"].nunique()
        )

        kpi4.metric(
            "Nombre de genres",
            df_filtre["Genre"].nunique()
        )

        # Création des graphiques

        figures = create_figures(
            df_filtre,
            region,
            top_n
        )

        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(
                figures[0],
                use_container_width=True
            )

        with col2:
            st.plotly_chart(
                figures[1],
                use_container_width=True
            )

        st.plotly_chart(
            figures[2],
            use_container_width=True
        )

        col3, col4 = st.columns(2)

        with col3:
            st.plotly_chart(
                figures[3],
                use_container_width=True
            )

        with col4:
            st.plotly_chart(
                figures[4],
                use_container_width=True
            )

        # Affichage des données filtrées

        with st.expander(
            "Afficher les données filtrées"
        ):
            st.dataframe(df_filtre)

        # Téléchargement CSV

        st.download_button(
            label="Télécharger les données filtrées",
            data=df_filtre.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="ventes_filtrees.csv",
            mime="text/csv"
        )


# ==========================================================
# 6. Interface conversationnelle de l'agent
# ==========================================================

with tab_chat:

    st.subheader("Assistant intelligent")

    st.write(
        "Posez vos questions en langage naturel "
        "sur les ventes de jeux vidéo."
    )

    st.caption(
        "L'assistant utilise Llama 3.2 et les outils MCP. "
        "Il analyse le dataset complet indépendamment "
        "des filtres du dashboard."
    )

    # Exemples de questions

    with st.expander("Exemples de questions"):

        st.markdown("""
        - Quel genre domine les ventes mondiales ?
        - Quelles sont les cinq plateformes les plus vendues ?
        - Compare les genres et les plateformes.
        - Et en Europe ?
        - Génère un dashboard des ventes mondiales.
        - Quel est le chiffre d'affaires en euros ?
        """)

    # Réinitialisation de la conversation

    if st.button("Nouvelle conversation"):

        st.session_state.messages = []
        st.session_state.thread_id = str(uuid4())

        st.rerun()

    # Affichage de l'historique

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            # Affichage des outils réellement utilisés

            if message.get("etapes"):

                with st.expander("Outils utilisés"):

                    for etape in message["etapes"]:

                        st.markdown(
                            f"**Outil : {etape['tool']}**"
                        )

                        st.code(
                            etape["sortie"],
                            language="text"
                        )

    # Saisie de la question

    question = st.chat_input(
        "Posez une question sur les ventes..."
    )

    if question:

        # Enregistrement de la question

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Exécution de l'agent

        with st.chat_message("assistant"):

            try:

                # Vérification de la disponibilité d'Ollama

                try:

                    with urlopen(
                        "http://localhost:11434/api/tags",
                        timeout=5
                    ) as response:
                        response.read()

                except Exception as e:

                    raise RuntimeError(
                        "Ollama est indisponible. "
                        "Vérifiez qu'Ollama est démarré."
                    ) from e

                # Appel de l'agent

                with st.spinner(
                    "L'agent analyse votre question..."
                ):

                    reponse, etapes = asyncio.run(
                        run_agent(
                            question,
                            st.session_state.thread_id
                        )
                    )

                # Affichage de la réponse

                st.markdown(reponse)

                # Affichage des outils utilisés

                if etapes:

                    with st.expander("Outils utilisés"):

                        for etape in etapes:

                            st.markdown(
                                f"**Outil : {etape['tool']}**"
                            )

                            st.code(
                                etape["sortie"],
                                language="text"
                            )

                # Enregistrement dans l'historique

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": reponse,
                    "etapes": etapes
                })

            except Exception as e:

                erreur = (
                    "Impossible d'exécuter l'agent. "
                    "Vérifiez Ollama, le modèle Llama 3.2 "
                    "et le serveur MCP.\n\n"
                    f"Détail : {e}"
                )

                st.error(erreur)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": erreur,
                    "etapes": []
                })
