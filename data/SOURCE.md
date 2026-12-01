## Identification du dataset

- Nom : Video Game Sales
- Auteur : GregorUT
- Source : Kaggle
- URL : https://www.kaggle.com/datasets/gregorut/videogamesales
- Date de récupération : 24 novembre 2026
- Licence : non renseignée dans la description consultée
- Fichier : vgsales.csv
- Dimensions : 16 598 lignes et 11 colonnes
- Années de sortie renseignées : 1980–2020

## Méthode de collecte

Les données proviennent du site VGChartz (https://www.vgchartz.com/) et ont été collectées par web scraping à l'aide de Python et de la bibliothèque BeautifulSoup.

Selon l'auteur, le dataset recense les jeux vidéo ayant dépassé 100 000 exemplaires vendus. Deux enregistrements ont été supprimés lors de la constitution du dataset en raison d'informations incomplètes.

Le script de collecte est disponible sur GitHub :
https://github.com/GregorUT/vgchartzScrape

## Description des variables

| Variable | Description |
|---|---|
| Rank | Classement selon les ventes mondiales |
| Name | Nom du jeu vidéo |
| Platform | Plateforme de sortie |
| Year | Année de sortie |
| Genre | Genre du jeu |
| Publisher | Éditeur |
| NA_Sales | Ventes en Amérique du Nord |
| EU_Sales | Ventes en Europe |
| JP_Sales | Ventes au Japon |
| Other_Sales | Ventes dans les autres régions |
| Global_Sales | Ventes mondiales |

Les ventes sont exprimées en millions d'exemplaires. Chaque ligne représente une entrée jeu/plateforme et non une transaction commerciale.

## Limites et biais

- Biais de sélection : le seuil de 100 000 exemplaires annoncé par l'auteur peut entraîner une sous-représentation des jeux ayant de faibles volumes de ventes.

- Biais temporel : les données historiques ne reflètent pas nécessairement le marché actuel.

- Qualité des données : 271 années de sortie et 58 éditeurs sont manquants.

- Limite financière : l'absence de prix ne permet pas de calculer le chiffre d'affaires.

- Limite temporelle : l'année de sortie ne correspond pas à l'année de réalisation des ventes.

- Fiabilité : les analyses dépendent de la qualité et de la couverture des données collectées sur VGChartz.

## Confidentialité

Le dataset ne contient aucune donnée personnelle identifiable.