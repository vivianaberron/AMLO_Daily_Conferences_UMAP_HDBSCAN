import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd  # asegúrate de tenerlo instalado: pip install pandas


# ============================================================
# FUNCIÓN DE CONSOLIDACIÓN JSON A DATAFRAME
# ============================================================

def consolidate_results_to_dataframe(json_path: str) -> pd.DataFrame:
    """
    Carga el JSON de resultados de process_directory.py y lo transforma en un DataFrame tabular.
    Cada fila = un tópico en un archivo.
    """
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[ERROR] No se pudo cargar el archivo JSON en {json_path}: {e}")
        return pd.DataFrame()
    
    # El JSON que genera tu script tiene la clave 'archivos_procesados'
    files_data = data.get("archivos_procesados", data)

    records = []

    for file_data in files_data:
        filename = file_data["filename"]

        # --- Extraer año/mes desde el nombre de archivo (ej. enero2019.txt) ---
        date_sortable = "0000-00"
        month_name = None
        year = None

        try:
            match = re.search(r"([a-záéíóúñ]+)(\d{4})", filename, re.IGNORECASE)
            if match:
                month_name = match.group(1).lower()
                year = match.group(2)

                month_map = {
                    "enero": 1,
                    "febrero": 2,
                    "marzo": 3,
                    "abril": 4,
                    "mayo": 5,
                    "junio": 6,
                    "julio": 7,
                    "agosto": 8,
                    "septiembre": 9,
                    "octubre": 10,
                    "noviembre": 11,
                    "diciembre": 12,
                }
                date_sortable = f"{year}-{month_map.get(month_name, 0):02d}"
        except Exception:
            pass  # si falla, se quedan valores "neutros"

        topics_dict = file_data.get("Temas_Dominantes_Auto_Descubiertos", {})

        # Si no hay tópicos, registramos el error
        if not topics_dict:
            records.append({
                "Fecha_Sortable": date_sortable,
                "Año": year,
                "Mes": month_name,
                "Archivo": filename,
                "Tópico_ID": "ERROR/NO_CLUSTERS",
                "Porcentaje": 0.0,
                "Palabras_Clave": file_data.get("Justificacion_Metodologica", ""),
                "Noun_Chunks_Muestra": [],
                "Status": "ERROR",
                "Tiempo_Procesamiento_seg": file_data.get("Metricas_Generales", {}).get("Tiempo_Procesamiento_seg", "N/A"),
            })
            continue

        # Si sí hay tópicos, una fila por tópico
        for topic_id, topic_data in topics_dict.items():
            records.append({
                "Fecha_Sortable": date_sortable,
                "Año": year,
                "Mes": month_name,
                "Archivo": filename,
                "Tópico_ID": topic_id,
                "Porcentaje": float(topic_data["Porcentaje_Aparicion"].strip("%")),
                "Palabras_Clave": ", ".join(topic_data["Palabras_Clave_Auto_Descubiertas"]),
                "Noun_Chunks_Muestra": topic_data["Sujetos_y_Objetos_Dominantes"],
                "Status": "OK",
                "Tiempo_Procesamiento_seg": file_data.get("Metricas_Generales", {}).get("Tiempo_Procesamiento_seg", "N/A"),
            })

    df = pd.DataFrame(records)
    df = df.sort_values(by="Fecha_Sortable").reset_index(drop=True)
    return df


# ============================================================
# FUNCIÓN DE ANÁLISIS Y EXPORTACIÓN
# ============================================================

def generate_analysis_report(input_json_path: str, output_csv_path: str):
    df = consolidate_results_to_dataframe(input_json_path)

    if df.empty:
        print("[ERROR] No hay datos válidos para generar el reporte.")
        return

    # --- 1. CLUSTERS EMERGENTES PARA ETIQUETADO MANUAL ---
    print("\n--- 1. CLUSTERS EMERGENTES (EVIDENCIA PARA ETIQUETADO MANUAL) ---")

    cluster_evidence = df.groupby("Tópico_ID").agg({
        "Palabras_Clave": lambda x: Counter(", ".join(x).split(", ")).most_common(5),
        "Noun_Chunks_Muestra": lambda x: Counter(
            [c.split(" (")[0].strip("'") for sublist in x for c in sublist]
        ).most_common(5),
        "Porcentaje": "sum",
        "Status": "first",
    }).reset_index()

    print("\nREVISE ESTA TABLA PARA ASIGNAR LOS MARCOS/TEMAS FINALES:")
    print("---------------------------------------------------------------")
    print(cluster_evidence[["Tópico_ID", "Palabras_Clave", "Noun_Chunks_Muestra", "Porcentaje"]])
    print("---------------------------------------------------------------")

    # --- 2. MATRIZ DE TENDENCIAS (TIEMPO x TÓPICO) ---

    pivot_table = df.pivot_table(
        index="Fecha_Sortable",
        columns="Tópico_ID",
        values="Porcentaje",
        fill_value=0.0,
    )

    pivot_table.to_csv(output_csv_path, float_format="%.2f")

    print(f"\n--- 2. MATRIZ DE FRECUENCIA TEMPORAL GENERADA ---")
    print(f"La matriz está lista para graficarse en: {output_csv_path}")
    print("Use 'Fecha_Sortable' como eje X y columnas Tópico_ID como líneas de tendencia.")


# ============================================================
# EJECUCIÓN DEL SCRIPT
# ============================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Genera un informe tabular y matriz de tendencias a partir del JSON de resultados."
    )
    parser.add_argument(
        "--input_json",
        type=str,
        default="resultados_analisis_final.json",  # <-- ajusta al nombre que tú usaste
        help="Ruta al archivo JSON generado por process_directory.py.",
    )
    parser.add_argument(
        "--output_csv",
        type=str,
        default="matriz_frecuencia_topicos.csv",
        help="Ruta al archivo CSV de salida para gráficas de tendencias.",
    )
    args = parser.parse_args()

    generate_analysis_report(args.input_json, args.output_csv)
