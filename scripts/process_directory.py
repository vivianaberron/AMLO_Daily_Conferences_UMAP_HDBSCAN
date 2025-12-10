import argparse
from pathlib import Path
import json
import time
from typing import List, Dict, Any

# Importar las funciones de tu módulo nlp_core
# La función load_models() debe ser llamada explícitamente.
from pipeline.nlp_core import run_unsupervised_pipeline, load_models

# ============================================================
#           FUNCIÓN PRINCIPAL DE PROCESAMIENTO EN BATCH
# ============================================================

def process_directory(input_dir: str, output_path: str):
    """
    Procesa todos los .txt en un directorio usando el pipeline NLP (UMAP+HDBSCAN).
    Guarda un archivo JSON con los resultados por archivo.
    """
    
    # 1. CARGA DE MODELOS
    # Esto soluciona que los modelos sean None.
    load_models()
    
    # Verificar si la carga falló
    try:
        # Se asume que NLP está definida globalmente en nlp_core después de la carga
        from pipeline.nlp_core import NLP 
        if NLP is None:
            print(f"\n[ERROR CRÍTICO] La carga de modelos NLP ha fallado. No se puede continuar.")
            return
    except ImportError:
        print("\n[ERROR CRÍTICO] Fallo en la estructura de importación. Verifique la carpeta 'pipeline'.")
        return


    print(f"\n[OFFLINE] Iniciando procesamiento de archivos en: {input_dir}")
    start_api_time = time.time()

    base_path = Path(input_dir)

    if not base_path.is_dir():
        print(f"[ERROR] El directorio '{input_dir}' no fue encontrado. Verifique la ruta.")
        return

    # Buscar y ordenar archivos .txt
    txt_files = sorted(base_path.glob("*.txt"))
    if not txt_files:
        print(f"[ERROR] No hay archivos '.txt' en el directorio: {input_dir}.")
        return

    all_results: List[Dict[str, Any]] = []
    default_error_metrics = {"Tiempo_Procesamiento_seg": "N/A", "Total_Oraciones_Documento": "N/A", "Oraciones_Analizadas": "N/A", "Clusters_Encontrados": "N/A"}

    for i, file_path in enumerate(txt_files):
        file_name = file_path.name
        print(f"[PROCESS] -> Analizando [{i+1}/{len(txt_files)}]: {file_name}")
        
        try:
            # Leer contenido
            text = file_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"[PROCESS]   ERROR al leer archivo: {e}")
            all_results.append({
                "filename": file_name,
                "Metricas_Generales": default_error_metrics,
                "Temas_Dominantes_Auto_Descubiertos": {},
                "Justificacion_Metodologica": f"ERROR de lectura/decodificación: {e}",
            })
            continue
            
        try:
            # Ejecutar el pipeline de análisis avanzado
            analysis = run_unsupervised_pipeline(text)

            # Si el pipeline retorna un dict con clave 'error'
            if "error" in analysis:
                all_results.append({
                    "filename": file_name,
                    "Metricas_Generales": analysis.get("Metricas_Generales", default_error_metrics),
                    "Temas_Dominantes_Auto_Descubiertos": {},
                    "Justificacion_Metodologica": f"ERROR en el pipeline: {analysis['error']}",
                })
            else:
                print(f"[PROCESS]   ✓ Procesado en {analysis['Metricas_Generales']['Tiempo_Procesamiento_seg']} segundos.")
                all_results.append({
                    "filename": file_name,
                    "Metricas_Generales": analysis["Metricas_Generales"],
                    "Temas_Dominantes_Auto_Descubiertos": analysis["Temas_Dominantes_Auto_Descubiertos"],
                    "Justificacion_Metodologica": analysis["Justificacion_Metodologica"],
                })

        except ValueError as v_err:
            # Captura la excepción de "Corpus insuficiente" (que lanzamos en nlp_core)
            print(f"[PROCESS]   ERROR: {v_err}")
            all_results.append({
                "filename": file_name,
                "Metricas_Generales": default_error_metrics,
                "Temas_Dominantes_Auto_Descubiertos": {},
                "Justificacion_Metodologica": f"ERROR: {v_err}",
            })
        except Exception as e:
             # Captura cualquier otro error durante el procesamiento NLP
            print(f"[PROCESS]   ERROR Desconocido en el Pipeline: {e}")
            all_results.append({
                "filename": file_name,
                "Metricas_Generales": default_error_metrics,
                "Temas_Dominantes_Auto_Descubiertos": {},
                "Justificacion_Metodologica": f"ERROR Desconocido en el Pipeline: {e}",
            })


    # --------------------------------------------------------------
    # GUARDADO FINAL
    # --------------------------------------------------------------

    end_api_time = time.time()
    total_duration = round(end_api_time - start_api_time, 2)
    
    final_output = {
        "tiempo_total_ejecucion_seg": total_duration,
        "archivos_procesados": all_results
    }
    
    output = Path(output_path)
    try:
        output.write_text(
            json.dumps(final_output, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print(f"\n[OFFLINE] Procesamiento terminado. Resultados guardados en: {output_path}")
        print(f"[TIEMPO TOTAL] {total_duration} segundos.")
    except Exception as e:
        print(f"\n[ERROR DE ESCRITURA] No se pudo guardar el archivo JSON en {output_path}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Procesa una carpeta completa de archivos .txt con NLP no supervisado.")

    parser.add_argument("--input", required=True, type=str,
        help="Ruta al directorio que contiene los .txt (ej: data/Archivos_amlo_txt)")

    parser.add_argument("--output", default="resultados_analisis_final.json", type=str,
        help="Archivo JSON a generar (ej: resultados.json)")

    args = parser.parse_args()

    process_directory(args.input, args.output)