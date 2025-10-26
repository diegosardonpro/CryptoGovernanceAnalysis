import pandas as pd
import os
import json

def export_to_csv(dataframe: pd.DataFrame, path: str, filename: str, index: bool = False):
    """
    Exporta un DataFrame de Pandas a un archivo CSV.

    Args:
        dataframe (pd.DataFrame): El DataFrame a exportar.
        path (str): La ruta del directorio donde se guardará el archivo (ej. 'data/raw/').
        filename (str): El nombre del archivo CSV (ej. 'btc_ohlcv.csv').
        index (bool): Si se debe incluir el índice del DataFrame en el archivo CSV.
    """
    full_path = os.path.join(path, filename)
    try:
        dataframe.to_csv(full_path, index=index)
        print(f"[INFO] Datos exportados exitosamente a: {full_path}")
    except Exception as e:
        print(f"[ERROR] No se pudo exportar el DataFrame a CSV en {full_path}: {e}")

def export_events_to_json(events_list: list, path: str, filename: str):
    """
    Exporta una lista de diccionarios de eventos a un archivo JSON.

    Args:
        events_list (list): La lista de diccionarios de eventos a exportar.
        path (str): La ruta del directorio donde se guardará el archivo (ej. 'data/processed/').
        filename (str): El nombre del archivo JSON (ej. 'governance_events.json').
    """
    full_path = os.path.join(path, filename)
    try:
        os.makedirs(path, exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            json.dump(events_list, f, ensure_ascii=False, indent=4)
        print(f"[INFO] Eventos exportados exitosamente a JSON en: {full_path}")
    except Exception as e:
        print(f"[ERROR] No se pudieron exportar los eventos a JSON en {full_path}: {e}")