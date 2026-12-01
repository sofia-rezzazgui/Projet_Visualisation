
import pandas as pd
import plotly.express as px
from langchain_core.tools import tool
from data_utils import BASE, load_data


# Colonnes de ventes disponibles
REGIONS = {
    "Global_Sales": "Monde",
    "NA_Sales": "Amérique du Nord",
    "EU_Sales": "Europe",
    "JP_Sales": "Japon",
    "Other_Sales": "Autres régions"
}


# ==========================================================
# 1. Filtrage des données
# ==========================================================

def filter_data(df, annees=None, genres=None,
                plateformes=None, editeurs=None):

    df = df.copy()

    if annees is not None:
        df = df[df["Year"].between(annees[0], annees[1])]

    if genres:
        df = df[df["Genre"].isin(genres)]

    if plateformes:
        df = df[df["Platform"].isin(plateformes)]

    if editeurs:
        df = df[df["Publisher"].isin(editeurs)]

    return df


# ==========================================================
# 2. Création des graphiques
# ==========================================================

def create_figures(df, region="Global_Sales", top_n=10):

    unite = "Ventes (millions d'exemplaires)"

    # Graphique 1 : ventes par genre
    genres = (
        df.groupby("Genre")[region]
        .sum()
        .nlargest(top_n)
        .reset_index()
    )

    fig1 = px.bar(
        genres,
        x=region,
        y="Genre",
        orientation="h",
        color=region,
        color_continuous_scale="Blues",
        title="Classement des genres",
        labels={region: unite}
    )

    fig1.update_yaxes(autorange="reversed")


    # Graphique 2 : ventes par plateforme
    plateformes = (
        df.groupby("Platform")[region]
        .sum()
        .nlargest(top_n)
        .reset_index()
    )

    plateformes = plateformes[plateformes[region] > 0]

    fig2 = px.treemap(
        plateformes,
        path=["Platform"],
        values=region,
        color=region,
        color_continuous_scale="Teal",
        title="Poids des principales plateformes"
    )


    # Graphique 3 : évolution temporelle
    annees = (
        df.dropna(subset=["Year"])
        .groupby("Year")[region]
        .sum()
        .reset_index()
        .sort_values("Year")
    )

    fig3 = px.area(
        annees,
        x="Year",
        y=region,
        title="Ventes cumulées selon l'année de sortie",
        labels={"Year": "Année de sortie", region: unite}
    )

    # Curseur interactif sur les années
    fig3.update_xaxes(rangeslider_visible=True)


    # Graphique 4 : répartition géographique
    ventes_regions = pd.DataFrame({
        "Region": [
            "Amérique du Nord",
            "Europe",
            "Japon",
            "Autres régions"
        ],
        "Ventes": [
            df["NA_Sales"].sum(),
            df["EU_Sales"].sum(),
            df["JP_Sales"].sum(),
            df["Other_Sales"].sum()
        ]
    })

    fig4 = px.pie(
        ventes_regions,
        names="Region",
        values="Ventes",
        hole=0.5,
        title="Répartition géographique des ventes"
    )

    fig4.update_traces(textinfo="label+percent")


    # Graphique 5 : comparaison des genres par région
    heatmap = df.groupby("Genre")[
        ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
    ].sum()

    heatmap.columns = [
        "Amérique du Nord",
        "Europe",
        "Japon",
        "Autres régions"
    ]

    fig5 = px.imshow(
        heatmap,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="Blues",
        title="Comparaison des genres par région",
        labels={"color": "Ventes (millions)"}
    )

    figures = [fig1, fig2, fig3, fig4, fig5]

    # Mise en forme commune
    for fig in figures:
        fig.update_layout(
            template="plotly_white",
            height=450,
            margin=dict(l=30, r=30, t=60, b=30)
        )

    return figures


# ==========================================================
# 3. Outil de génération du dashboard
# ==========================================================

@tool
def make_dashboard(
    region: str = "Global_Sales",
    top_n: int = 10
) -> str:
    """Génère un dashboard HTML interactif des ventes de jeux vidéo
    et retourne les indicateurs réellement calculés.
    region : Global_Sales, NA_Sales, EU_Sales, JP_Sales, Other_Sales.
    top_n : nombre de résultats entre 1 et 50.
    Les ventes sont exprimées en millions d'exemplaires.
    """

    try:

        if region not in REGIONS:
            return "Erreur : Colonne de ventes inconnue"

        if not 1 <= top_n <= 50:
            return "Erreur : Nombre de résultats invalide"

        df = load_data()

        if df.empty:
            return "Erreur : Le dataset est vide"

        figures = create_figures(df, region, top_n)

        # Calcul des indicateurs clés
        total = df[region].sum()
        nb_jeux = df["Name"].nunique()
        nb_genres = df["Genre"].nunique()
        nb_plateformes = df["Platform"].nunique()

        # Création du fichier HTML
        dossier = BASE / "assets"
        dossier.mkdir(exist_ok=True)

        chemin = dossier / "dashboard.html"

        html = f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <title>Video Game Sales Analytics</title>

            <style>

                body {{
                    font-family: Arial, sans-serif;
                    background: #f1f5f9;
                    color: #1e293b;
                    margin: 30px;
                }}

                h1 {{
                    text-align: center;
                    color: #172554;
                }}

                .subtitle {{
                    text-align: center;
                    color: #64748b;
                }}

                .kpis {{
                    display: grid;
                    grid-template-columns: repeat(4, 1fr);
                    gap: 20px;
                    margin: 30px 0;
                }}

                .kpi {{
                    background: white;
                    padding: 20px;
                    border-radius: 12px;
                    text-align: center;
                    border-top: 4px solid #2563eb;
                }}

                .kpi h2 {{
                    color: #2563eb;
                }}

                .dashboard {{
                    display: grid;
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                    gap: 20px;
                }}

                .graphique {{
                    background: white;
                    padding: 15px;
                    border-radius: 12px;
                }}

                @media (max-width: 900px) {{
                    .dashboard, .kpis {{
                        grid-template-columns: 1fr;
                    }}
                }}

            </style>
        </head>

        <body>

            <h1>Video Game Sales Analytics</h1>

            <p class="subtitle">
                Analyse des ventes — {REGIONS[region]}
            </p>

            <div class="kpis">

                <div class="kpi">
                    Ventes (millions)
                    <h2>{total:.2f}</h2>
                </div>

                <div class="kpi">
                    Titres distincts
                    <h2>{nb_jeux}</h2>
                </div>

                <div class="kpi">
                    Genres
                    <h2>{nb_genres}</h2>
                </div>

                <div class="kpi">
                    Plateformes
                    <h2>{nb_plateformes}</h2>
                </div>

            </div>

            <div class="dashboard">
        """

        # Ajout des cinq graphiques au fichier HTML
        for i, fig in enumerate(figures):

            html += '<div class="graphique">'

            html += fig.to_html(
                full_html=False,
                include_plotlyjs=(i == 0)
            )

            html += "</div>"

        html += """
            </div>
        </body>
        </html>
        """

        # Enregistrement du dashboard HTML
        chemin.write_text(html, encoding="utf-8")

        # Calcul des résultats complémentaires
        ventes_genres = df.groupby("Genre")[region].sum()

        ventes_plateformes = df.groupby("Platform")[region].sum()

        ventes_annees = (
            df.dropna(subset=["Year"])
            .groupby("Year")[region]
            .sum()
        )

        genre_dominant = ventes_genres.idxmax()
        plateforme_dominante = ventes_plateformes.idxmax()

        # Identification de l'année de sortie dominante
        if not ventes_annees.empty:
            annee_pic = (
                f"{ventes_annees.idxmax()} : "
                f"{ventes_annees.max():.2f} millions d'exemplaires"
            )
        else:
            annee_pic = "Indisponible"

        # Transmission des résultats réels à l'agent
        return (
            f"Dashboard généré avec succès : {chemin}\n"
            f"Région : {REGIONS[region]}\n"
            f"Top N : {top_n}\n"
            f"Ventes totales : {total:.2f} millions d'exemplaires\n"
            f"Titres distincts : {nb_jeux}\n"
            f"Nombre de genres : {nb_genres}\n"
            f"Nombre de plateformes : {nb_plateformes}\n"
            f"Genre dominant : {genre_dominant}\n"
            f"Ventes du genre dominant : "
            f"{ventes_genres.max():.2f} millions d'exemplaires\n"
            f"Plateforme dominante : {plateforme_dominante}\n"
            f"Ventes sur la plateforme dominante : "
            f"{ventes_plateformes.max():.2f} millions d'exemplaires\n"
            f"Année de sortie avec les ventes cumulées "
            f"les plus élevées : {annee_pic}\n"
            f"5 graphiques interactifs et 4 indicateurs clés générés.\n"
            f"Les ventes sont exprimées en millions d'exemplaires, "
            f"et non en euros.\n"
            f"Le dataset ne contient pas les prix des jeux. "
            f"Le chiffre d'affaires ne peut donc pas être calculé.\n"
            f"Le dashboard ne contient pas de classement individuel "
            f"des jeux vidéo."
        )

    except Exception as e:
        return f"Erreur : {e}"
