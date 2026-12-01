from pathlib import Path
import pandas as pd
BASE = Path(__file__).resolve().parent

def load_data():
    """Même nettoyage pour le notebook, le serveur et les graphiques."""
    df = pd.read_csv(BASE / 'data' / 'vgsales.csv').drop_duplicates()
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce').astype('Int64')
    df['Publisher'] = df['Publisher'].fillna('Inconnu')
    return df

def aggregate(dimension, region='Global_Sales'):
    if dimension not in ['Genre', 'Platform', 'Year', 'Publisher']:
        raise ValueError('Dimension autorisée : Genre, Platform, Year, Publisher')
    if region not in ['Global_Sales','NA_Sales','EU_Sales','JP_Sales','Other_Sales']:
        raise ValueError('Colonne de ventes inconnue')
    return load_data().groupby(dimension, dropna=True)[region].sum().reset_index()
