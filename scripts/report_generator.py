import json
from pathlib import Path
from collections import Counter, defaultdict
import itertools
import csv

def build_semantic_network(json_path: str, min_chunk_freq: int = 3, min_edge_weight: int = 2):
    """
    Lee el JSON de resultados del pipeline y construye una red semántica básica
    basada en la coocurrencia de noun chunks dentro del mismo tópico.
    """
    json_path = Path(json_path)
    data = json.loads(json_path.read_text(encoding="utf-8"))

    archivos = data.get("archivos_procesados", [])

    # Contadores globales
    chunk_global_counts = Counter()
    edge_counts = Counter()

    for file_entry in archivos:
        temas = file_entry.get("Temas_Dominantes_Auto_Descubiertos", {})
        for topic_name, topic_data in temas.items():
            # Lista de noun chunks en este tópico
            chunks_raw = topic_data.get("Sujetos_y_Objetos_Dominantes", [])
            # Los chunks vienen en formato "'texto' (X veces)", nos quedamos con el texto
            chunks_clean = []
            for ch in chunks_raw:
                # ejemplo: "'el gobierno' (3 veces)"
                if "'" in ch:
                    # tomar lo que está entre la primera y segunda comilla simple
                    try:
                        inner = ch.split("'")[1].strip()
                        if inner:
                            chunks_clean.append(inner)
                    except Exception:
                        continue

            # Actualizar conteos globales de nodos
            chunk_global_counts.update(chunks_clean)

            # Coocurrencias dentro del mismo tópico
            for a, b in itertools.combinations(sorted(set(chunks_clean)), 2):
                edge = tuple(sorted((a, b)))
                edge_counts[edge] += 1

    # Filtrar nodos poco frecuentes
    valid_chunks = {chunk for chunk, c in chunk_global_counts.items() if c >= min_chunk_freq}

    # Filtrar edges según:
    #   - frecuencia mínima
    #   - ambos nodos sean "válidos"
    filtered_edges = []
    for (a, b), w in edge_counts.items():
        if w >= min_edge_weight and a in valid_chunks and b in valid_chunks:
            filtered_edges.append((a, b, w))

    # Guardar nodes.csv
    with open("nodes.csv", "w", newline="", encoding="utf-8") as f_nodes:
        writer = csv.writer(f_nodes)
        writer.writerow(["id", "label", "weight"])
        for chunk in sorted(valid_chunks):
            writer.writerow([chunk, chunk, chunk_global_counts[chunk]])

    # Guardar edges.csv
    with open("edges.csv", "w", newline="", encoding="utf-8") as f_edges:
        writer = csv.writer(f_edges)
        writer.writerow(["source", "target", "weight"])
        for a, b, w in filtered_edges:
            writer.writerow([a, b, w])

    print(f"[NETWORK] Nodos guardados en nodes.csv ({len(valid_chunks)} nodos).")
    print(f"[NETWORK] Aristas guardadas en edges.csv ({len(filtered_edges)} edges).")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Construye una red semántica a partir del JSON de tópicos.")
    parser.add_argument("--input", required=True, help="Ruta al JSON generado por process_directory.py")
    parser.add_argument("--min_chunk_freq", type=int, default=3, help="Frecuencia mínima global de un noun chunk para ser nodo.")
    parser.add_argument("--min_edge_weight", type=int, default=2, help="Frecuencia mínima de coocurrencia para una arista.")
    args = parser.parse_args()

    build_semantic_network(args.input, args.min_chunk_freq, args.min_edge_weight)
