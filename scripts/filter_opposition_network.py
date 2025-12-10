import argparse
import csv
from pathlib import Path
import networkx as nx  # pip install networkx


def load_graph(nodes_path: str, edges_path: str) -> nx.Graph:
    G = nx.Graph()

    # Leer nodos
    with open(nodes_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            node_id = row["id"]
            label = row.get("label", node_id)
            try:
                weight = float(row.get("weight", 1))
            except ValueError:
                weight = 1.0
            G.add_node(node_id, label=label, weight=weight)

    # Leer aristas
    with open(edges_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = row["source"]
            tgt = row["target"]
            try:
                w = float(row.get("weight", 1))
            except ValueError:
                w = 1.0
            if src in G.nodes and tgt in G.nodes:
                # Si ya existe esa arista, sumamos pesos
                if G.has_edge(src, tgt):
                    G[src][tgt]["weight"] += w
                else:
                    G.add_edge(src, tgt, weight=w)

    return G


def compute_metrics(G: nx.Graph):
    # Grado simple
    degrees = dict(G.degree())
    nx.set_node_attributes(G, degrees, "degree")

    # Betweenness centrality
    print("[METRICS] Calculando betweenness centrality...")
    betw = nx.betweenness_centrality(G, weight="weight", normalized=True)
    nx.set_node_attributes(G, betw, "betweenness")

    # Comunidades (modularity greedy)
    print("[METRICS] Calculando comunidades (modularity)...")
    from networkx.algorithms import community

    communities = community.greedy_modularity_communities(G, weight="weight")
    comm_id = {}
    for i, comm in enumerate(communities):
        for node in comm:
            comm_id[node] = i
    nx.set_node_attributes(G, comm_id, "community")


def filter_graph(
    G: nx.Graph,
    min_node_weight: float,
    min_degree: int,
    min_edge_weight: float,
) -> nx.Graph:
    # Filtrar nodos por weight y degree
    keep_nodes = [
        n
        for n, d in G.nodes(data=True)
        if d.get("weight", 0) >= min_node_weight and d.get("degree", 0) >= min_degree
    ]

    H = G.subgraph(keep_nodes).copy()

    # Filtrar aristas por peso mínimo
    edges_to_remove = [
        (u, v)
        for u, v, d in H.edges(data=True)
        if d.get("weight", 0) < min_edge_weight
    ]
    H.remove_edges_from(edges_to_remove)

    # Eliminar nodos aislados
    isolated = list(nx.isolates(H))
    H.remove_nodes_from(isolated)

    return H


def export_graph(G: nx.Graph, nodes_out: Path, edges_out: Path):
    # Exportar nodos
    with nodes_out.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["id", "label", "weight", "degree", "betweenness", "community"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for n, d in G.nodes(data=True):
            writer.writerow(
                {
                    "id": n,
                    "label": d.get("label", n),
                    "weight": d.get("weight", 1),
                    "degree": d.get("degree", 0),
                    "betweenness": d.get("betweenness", 0),
                    "community": d.get("community", -1),
                }
            )

    # Exportar aristas
    with edges_out.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["source", "target", "weight"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for u, v, d in G.edges(data=True):
            writer.writerow(
                {
                    "source": u,
                    "target": v,
                    "weight": d.get("weight", 1),
                }
            )


def main():
    parser = argparse.ArgumentParser(
        description="Filtra la red de oposición y calcula métricas básicas."
    )
    parser.add_argument(
        "--nodes",
        required=True,
        help="Ruta a oposicion_nodes.csv",
    )
    parser.add_argument(
        "--edges",
        required=True,
        help="Ruta a oposicion_edges.csv",
    )
    parser.add_argument(
        "--min_node_weight",
        type=float,
        default=3,
        help="Frecuencia mínima global de un nodo para conservarlo (default=3).",
    )
    parser.add_argument(
        "--min_degree",
        type=int,
        default=2,
        help="Grado mínimo de un nodo para conservarlo (default=2).",
    )
    parser.add_argument(
        "--min_edge_weight",
        type=float,
        default=2,
        help="Peso mínimo de una arista para conservarla (default=2).",
    )
    parser.add_argument(
        "--output_prefix",
        type=str,
        default="results/networks/oposicion_filtered_",
        help="Prefijo para los CSV de salida.",
    )
    args = parser.parse_args()

    G = load_graph(args.nodes, args.edges)
    print(f"[INFO] Grafo oposición original: {G.number_of_nodes()} nodos, {G.number_of_edges()} edges")

    compute_metrics(G)

    H = filter_graph(
        G,
        min_node_weight=args.min_node_weight,
        min_degree=args.min_degree,
        min_edge_weight=args.min_edge_weight,
    )
    print(f"[INFO] Grafo oposición filtrado: {H.number_of_nodes()} nodos, {H.number_of_edges()} edges")

    nodes_out = Path(args.output_prefix + "nodes.csv")
    edges_out = Path(args.output_prefix + "edges.csv")

    export_graph(H, nodes_out, edges_out)
    print(f"[OUT] Nodos oposición filtrados: {nodes_out}")
    print(f"[OUT] Aristas oposición filtradas: {edges_out}")


if __name__ == "__main__":
    main()