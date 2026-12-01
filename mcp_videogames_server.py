from mcp.server.fastmcp import FastMCP
from data_utils import load_data, aggregate

# Création du serveur MCP
mcp = FastMCP("VideoGameSales")

# Colonnes de ventes autorisées
REGIONS = [
    "Global_Sales",
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales"
]


# Description du jeu de données
@mcp.tool()
def describe_dataset() -> str:
    """Décrit les colonnes, le volume et la couverture des données de jeux vidéo."""

    try:
        # Chargement des données nettoyées
        df = load_data()

        # Retour des informations principales du dataset
        return (
            f"{len(df)} lignes ; "
            f"colonnes : {list(df.columns)} ; "
            f"années {df.Year.min()}–{df.Year.max()} ; "
            f"ventes en millions d'exemplaires ; "
            f"{df.Year.isna().sum()} années inconnues."
        )

    except Exception as e:
        return f"Erreur : {e}"


# Classement des ventes par genre, plateforme ou éditeur
@mcp.tool()
def sales_by_group(
    dimension: str,
    region: str = "Global_Sales",
    n: int = 5
) -> str:
    """Classe les ventes par Genre, Platform ou Publisher.
    region : Global_Sales, NA_Sales, EU_Sales, JP_Sales,
    Other_Sales. n entre 1 et 50."""

    try:
        # Vérification des paramètres reçus
        if dimension not in ["Genre", "Platform", "Publisher"]:
            raise ValueError("Dimension invalide")

        if region not in REGIONS:
            raise ValueError("Région invalide")

        if not 1 <= n <= 50:
            raise ValueError("Nombre de résultats invalide")

        # Regroupement des données et somme des ventes
        df = aggregate(dimension, region)

        # Tri décroissant et sélection des n premiers résultats
        df = df.sort_values(region, ascending=False).head(n)

        # Conversion du DataFrame en texte avec deux décimales
        return (
            df.to_string(
                index=False,
                float_format=lambda x: f"{x:.2f}"
            )
            + "\nUnité : millions d'exemplaires."
        )

    # Gestion des erreurs
    except Exception as e:
        return f"Erreur : {e}"


# Analyse des ventes par année de sortie
@mcp.tool()
def sales_by_year(region: str = "Global_Sales") -> str:
    """Calcule les ventes cumulées par année de sortie connue
    et identifie l'année ayant les ventes les plus élevées.
    region : Global_Sales, NA_Sales, EU_Sales, JP_Sales,
    Other_Sales."""

    try:
        # Vérification de la région
        if region not in REGIONS:
            raise ValueError("Région invalide")

        # Regroupement des ventes par année
        df = aggregate("Year", region)

        # Suppression des années inconnues et tri par année
        df = df.dropna(subset=["Year"]).sort_values("Year")

        # Vérification que le DataFrame n'est pas vide
        if df.empty:
            return "Aucune année de sortie disponible."

        # Récupération de la ligne ayant les ventes maximales
        maximum = df.loc[df[region].idxmax()]

        # Retour de l'année dominante et du détail des ventes
        return (
            f"Région : {region}\n"
            f"Année de sortie dominante : {int(maximum['Year'])}\n"
            f"Ventes cumulées maximales : {maximum[region]:.2f} "
            f"millions d'exemplaires.\n\n"
            "Détail des ventes par année de sortie :\n"
            + df.to_string(
                index=False,
                float_format=lambda x: f"{x:.2f}"
            )
            + "\nUnité : millions d'exemplaires."
            + "\nSeules les observations sans année sont exclues."
            + "\nYear représente l'année de sortie du jeu, "
              "et non l'année de transaction."
        )

    except Exception as e:
        return f"Erreur : {e}"


# Calcul des statistiques descriptives
@mcp.tool()
def numeric_stats(column: str = "Global_Sales") -> str:
    """Calcule la somme, la moyenne, la médiane,
    le minimum et le maximum d'une colonne de ventes."""

    try:
        # Vérification de la colonne demandée
        if column not in REGIONS:
            raise ValueError("Colonne de ventes inconnue")

        # Chargement et sélection de la colonne de ventes
        s = load_data()[column]

        # Calcul des statistiques et retour sous forme de texte
        return (
            f"{column} : "
            f"somme={s.sum():.2f}, "
            f"moyenne={s.mean():.2f}, "
            f"médiane={s.median():.2f}, "
            f"min={s.min():.2f}, "
            f"max={s.max():.2f} "
            "(millions d'exemplaires)"
        )

    except Exception as e:
        return f"Erreur : {e}"


# Lancement du serveur si le fichier est exécuté directement
if __name__ == "__main__":
    # Communication via les entrées et sorties standard
    mcp.run(transport="stdio")