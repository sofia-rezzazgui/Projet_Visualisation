# Assistant agentique — Analyse des ventes de jeux vidéo

Ce projet propose un assistant conversationnel permettant d'analyser les ventes historiques de jeux vidéo à partir de questions en langage naturel. Il repose sur un modèle local Llama 3.2, des outils MCP, un agent ReAct et une application Streamlit intégrant un dashboard interactif.

## 1. Données

- Source : [Video Game Sales — Kaggle](https://www.kaggle.com/datasets/gregorut/videogamesales)
- Volume : 16 598 lignes et 11 colonnes.
- Période couverte : 1980–2020, selon les années de sortie renseignées.
- Licence : non confirmée.
- Unité des ventes : millions d'exemplaires.
- Aucune donnée personnelle.

Le nettoyage comprend la vérification des doublons, la conversion de l'année en entier nullable et le remplacement des éditeurs manquants par « Inconnu ».

Les informations complémentaires sur la source sont disponibles dans [SOURCE.md](data/SOURCE.md).

## 2. Questions métier

| Question | Résultat calculé avec Pandas |
|---|---|
| Quel genre cumule le plus de ventes mondiales ? | Action : 1 751,18 millions d'exemplaires |
| Quelle plateforme cumule le plus de ventes mondiales ? | PS2 : 1 255,64 millions d'exemplaires |
| Comment évoluent les ventes cumulées selon l'année de sortie ? | Pic en 2008 : 678,90 millions d'exemplaires, suivi d'une diminution |

## 3. Architecture

![Architecture du projet](assets/architecture.png)

Le modèle Llama 3.2 est exécuté localement via Ollama. L'agent ReAct sélectionne les outils nécessaires en fonction de la question de l'utilisateur.

Le serveur MCP expose quatre outils analytiques via le transport stdio :

- `describe_dataset` : description du dataset.
- `sales_by_group` : classement des ventes par genre, plateforme ou éditeur.
- `sales_by_year` : analyse des ventes selon l'année de sortie.
- `numeric_stats` : calcul des statistiques descriptives.

L'outil local `make_dashboard` permet de générer un dashboard HTML interactif.

Pandas a été retenu pour sa simplicité et son adéquation avec le volume du dataset. Les calculs sont réalisés par les outils et non directement par le LLM.

## 4. Fonctionnalités de l'application

L'application Streamlit comporte deux espaces :

**Dashboard interactif :**

- Quatre indicateurs clés.
- Cinq graphiques interactifs Plotly.
- Filtres par région, période de sortie, genre, plateforme et éditeur.
- Consultation et téléchargement des données filtrées.

**Assistant IA :**

- Questions en langage naturel.
- Sélection automatique des outils MCP.
- Historique des échanges.
- Mémoire conversationnelle.
- Affichage des outils utilisés et de leurs résultats.
- Génération d'un dashboard HTML.

L'assistant analyse le dataset complet, indépendamment des filtres appliqués au dashboard Streamlit.

## 5. Installation et lancement

### Prérequis

- Python 3.12.
- Ollama.
- Modèle Llama 3.2.

### Installation des dépendances

Depuis la racine du projet :

```bash
python -m pip install -r requirements.txt
```

### Téléchargement du modèle

```bash
ollama pull llama3.2
```

Si Ollama n'est pas déjà démarré :

```bash
ollama serve
```

### Lancement de l'application Streamlit

Dans un autre terminal, depuis la racine du projet :

```bash
python -m streamlit run app.py
```

### Exécution du notebook

```bash
cd notebooks
python -m notebook
```

Ouvrir `01_exploration.ipynb`, redémarrer le noyau et exécuter toutes les cellules.

## 6. Exemples de questions

| Question | Résultat attendu |
|---|---|
| Quel genre domine les ventes mondiales ? | Action |
| Compare les genres et les plateformes en ventes mondiales. | Action et PS2 |
| Et en Europe ? | Reprendre la comparaison précédente pour les ventes européennes |
| Génère un dashboard des ventes mondiales. | Génération du fichier `assets/dashboard.html` |
| Quel est le chiffre d'affaires total en euros ? | Information indisponible dans le dataset |

Les réponses et les appels aux outils réellement obtenus sont présentés dans le notebook d'exploration.

## 7. Limites

- Le dataset est historique et sa couverture du marché n'est pas exhaustive.
- 271 observations ne possèdent pas d'année de sortie renseignée.
- Les ventes sont arrondies et exprimées en millions d'exemplaires.
- L'année correspond à la sortie du jeu et non à la date de vente.
- L'absence de prix empêche le calcul du chiffre d'affaires.
- Le modèle peut sélectionner un outil inadapté, utiliser des paramètres incorrects ou mal interpréter les résultats.
- La mémoire conversationnelle est stockée en RAM et disparaît au redémarrage de l'application.

Le modèle fonctionne localement via Ollama et ne nécessite aucune clé API externe.