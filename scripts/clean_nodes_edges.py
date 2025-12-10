import argparse
import csv

STOPWORDS = {
    "ello", "lo", "los", "que", "cómo", "como",
    "le", "esto", "eso"
}

def clean_nodes(nodes_in, nodes_out):
    kept = set()
    cleaned_rows = []

    with open(nodes_in, encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            node_id = row["id"].strip()

            # filtrar stopwords exactas y case-insensitive
            if node_id.lower() in STOPWORDS:
                continue

            kept.add(node_id)
            cleaned_rows.append(row)

    # exportar
    with open(nodes_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cleaned_rows[0].keys())
        writer.writeheader()
        writer.writerows(cleaned_rows)

    return kept


def clean_edges(edges_in, edges_out, valid_nodes):
    cleaned_edges = []

    with open(edges_in, encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            src = row["source"].strip()
            tgt = row["target"].strip()

            # conservar solo edges cuyos dos nodos sigan existiendo
            if src in valid_nodes and tgt in valid_nodes:
                cleaned_edges.append(row)

    # exportar
    with open(edges_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cleaned_edges[0].keys())
        writer.writeheader()
        writer.writerows(cleaned_edges)


def main():
    parser = argparse.ArgumentParser(description="Limpia nodos basura y actualiza edges.")
    parser.add_argument("--nodes", required=True, help="CSV original de nodos")
    parser.add_argument("--edges", required=True, help="CSV original de edges")
    parser.add_argument("--out_nodes", default="clean_nodes.csv")
    parser.add_argument("--out_edges", default="clean_edges.csv")
    args = parser.parse_args()

    print("[CLEAN] Limpiando nodos...")
    valid = clean_nodes(args.nodes, args.out_nodes)

    print("[CLEAN] Limpiando edges...")
    clean_edges(args.edges, args.out_edges, valid)

    print(f"[OK] Nodos limpios → {args.out_nodes}")
    print(f"[OK] Edges limpios → {args.out_edges}")
    print(f"[INFO] Nodos finales: {len(valid)}")


if __name__ == "__main__":
    main()
