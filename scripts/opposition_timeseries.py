import argparse
import json
import re
from pathlib import Path

import pandas as pd


# -----------------------------
# Utilidades para fechas (código no modificado)
# -----------------------------

MONTH_MAP = {
    'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6,
    'julio': 7, 'agosto': 8, 'septiembre': 9, 'setiembre': 9,
    'octubre': 10, 'noviembre': 11, 'diciembre': 12
}


def extract_date_from_filename(filename: str):
    """
    Extrae (Año, Mes_nombre, Fecha_Sortable) a partir de algo tipo 'enero2019.txt'.
    Si falla, devuelve valores nulos.
    """
    name = Path(filename).stem.lower()
    match = re.search(r'([a-záéíóúñ]+)(\d{4})', name)
    if not match:
        return None, None, "0000-00"

    month_name = match.group(1)
    year = match.group(2)

    # Normalizar mes (quitar acentos)
    month_norm = (
        month_name.replace('á', 'a')
                  .replace('é', 'e')
                  .replace('í', 'i')
                  .replace('ó', 'o')
                  .replace('ú', 'u')
    )
    month_num = MONTH_MAP.get(month_norm, 0)

    fecha_sortable = f"{year}-{month_num:02d}"
    return year, month_norm, fecha_sortable


# -----------------------------
# Núcleo: extraer tópicos de oposición del JSON (código no modificado)
# -----------------------------

def build_opposition_timeseries(json_path: str, roots=None) -> pd.DataFrame:
    """
    Lee el JSON de resultados (process_directory) y construye
    una serie temporal agregada de tópicos que contienen los lexemas
    de oposición (por defecto: 'opos', 'oposic') en sus palabras clave
    o noun chunks.
    """
    if roots is None:
        roots = ["opos", "oposic"]

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    files_data = data.get("archivos_procesados", data)

    records = []

    for file_data in files_data:
        filename = file_data.get("filename", "desconocido.txt")
        year, month_name, fecha_sortable = extract_date_from_filename(filename)

        temas = file_data.get("Temas_Dominantes_Auto_Descubiertos", {})

        for topic_id, topic_data in temas.items():
            palabras = topic_data.get("Palabras_Clave_Auto_Descubiertas", [])
            noun_chunks = topic_data.get("Sujetos_y_Objetos_Dominantes", [])

            texto = " ".join(palabras) + " " + " ".join(noun_chunks)
            texto_low = texto.lower()

            if any(root in texto_low for root in roots):
                pct_str = topic_data.get("Porcentaje_Aparicion", "0").replace("%", "").strip()
                try:
                    pct = float(pct_str)
                except ValueError:
                    pct = 0.0

                records.append(
                    {
                        "Fecha_Sortable": fecha_sortable,
                        "Año": year,
                        "Mes": month_name,
                        "Archivo": filename,
                        "Tópico_ID": topic_id,
                        "Porcentaje": pct,
                        "Palabras_Clave": ", ".join(palabras),
                        "Noun_Chunks": noun_chunks,
                    }
                )

    if not records:
        print("[WARN] No se encontraron tópicos con raíces de oposición en el JSON.")
        return pd.DataFrame()

    df = pd.DataFrame(records)

    # Serie agregada por mes
    serie = (
        df.groupby("Fecha_Sortable")["Porcentaje"]
        .sum()
        .reset_index()
        .rename(columns={"Porcentaje": "Porcentaje_Oposicion_Total"})
        .sort_values("Fecha_Sortable")
    )

    return serie


def main():
    parser = argparse.ArgumentParser(
        description="Genera serie temporal del lexema 'oposición' a partir del JSON de resultados."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Ruta al JSON generado por process_directory.py (ej. data/resultados.json)",
    )
    parser.add_argument(
        "--output",
        default="results/trends/serie_oposicion.csv",
        help="Ruta al CSV de salida (ej. results/trends/serie_oposicion.csv)",
    )
    args = parser.parse_args()
    
    # LISTA DE RAÍCES AMPLIADA DEL USUARIO
    # Nota: Se han simplificado los nombres compuestos (ej. "felipe calderon" -> "calderon")
    # para que la lógica de substring simple funcione mejor en el código.
    expanded_roots = [
    # --- Marco de Conflicto ---
    "confront", "violenc", "resist", "oposic", "opos", "enemig", "enoj",
    "vencer", "atac", "bloque", "contrario", "afectar", "interes",
    "pensar", "civil", "cambio", "opon", "conflict",

    # --- Marco de Descalificación ---
    "conserv", "advers", "opositor", "corrup", "fraude", "neoporf",
    "critica", "decir", "tener", "gustar", "querer", "ayudar",
    "acus", "denunc", "retrograd", "antagon",

    # --- Marco de Colaboración ---
    "evitar", "no confront", "dialog", "acord", "consens", "cooper",
    "colabor", "unir", "sumar", "conjunt", "trabaj", "apoy",
    "coincid", "constru", "resolver", "concili"
]
    serie = build_opposition_timeseries(args.input, roots=expanded_roots)

    if serie.empty:
        print("[ERROR] No se generó ninguna fila en la serie temporal (sin tópicos de oposición).")
        return

    # Crear carpeta si no existe
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    serie.to_csv(out_path, index=False, float_format="%.2f")
    print(f"[OUT] Serie temporal de oposición guardada en: {out_path}")


if __name__ == "__main__":
    main()