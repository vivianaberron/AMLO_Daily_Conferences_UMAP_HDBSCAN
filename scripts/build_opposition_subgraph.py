#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path
from typing import List

import networkx as nx  # pip install networkx


# ============================================================
#          RAÍCES EXPANDIDAS PARA EL CAMPO "OPOSICIÓN"
# ============================================================

EXPANDED_ROOTS = [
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


def read_roots(raw: List[str]) -> List[str]:
    """
    Normaliza la lista de raíces a minúsculas, sin espacios vacíos.
    Si el usuario no pasa nada por CLI, usamos EXPANDED_ROOTS.
    """
    if not raw:
        return [r.lower() for r in EXPANDED_ROOTS]

    roots = [r.strip().lower() for r in raw if r.strip()]
    return roots or [r.lower() for r in EXPANDED_ROOTS]


def load_graph(nodes_path: str, edges_path: str) -> nx.Graph:
    G = nx.Graph()

    # Leer nodos
    with open(nodes_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            node_id = row.get("id")
            if not node_id:
                continue
            label = row.get("label", node_id)
            try:
                weight = float(row.get("weight", 1) or 1)
            except ValueError:
                weight = 1.0
            G.add_node(node_id, label=label, weight=weight)

    # Leer aristas
    with open(edges_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = row.get("source")
            tgt = row.get("target")
            if not src or not tgt:
                continue
            try:
                w = float(row.get("weight", 1) or 1)
            except ValueError:
                w = 1.0
            if src in G.nodes and tgt in G.nodes:
                if G.has_edge(src, tgt):
                    G[src][tgt]["weight"] += w
                else:
                    G.add_edge(src, tgt, weight=w)

    return G


def is_opposition_node(node_id: str, attrs: dict, roots: List[str]) -> bool:
    """
    Marca como 'nodo oposición/campo oposición' cualquier nodo cuyo id o label
    contenga alguna de las raíces EXPANDED_ROOTS (o las que se pasen por CLI).
    """
    text = (node_id + " " + attrs.get("label", "")).lower()
    return any(root in text for root in roots)


def build_opposition_subgraph(
    G: nx.Graph,
    roots: List[str],
    min_weight: float = 1.0,
) -> nx.Graph:
    # Nodos raíz: contienen alguna raíz y superan min_weight
    root_nodes = [
        n for n, d in G.nodes(data=True)
        if is_opposition_node(n, d, roots) and d.get("weight", 0) >= min_weight
    ]

    print(f"[INFO] Nodos raíz del campo oposición (EXPANDED_ROOTS) encontrados: {len(root_nodes)}")
    if root_nodes:
        print("[DEBUG] Ejemplos de nodos raíz:", root_nodes[:20])

    if not root_nodes:
        return nx.Graph()

    # Vecinos de 1 salto
    final_nodes = set(root_nodes)
    for n in root_nodes:
        final_nodes.update(G.neighbors(n))

    H = G.subgraph(final_nodes).copy()
    print(f"[INFO] Subred del campo oposición: {H.number_of_nodes()} nodos, {H.number_of_edges()} edges")
    return H


def export_graph(G: nx.Graph, nodes_out: Path, edges_out: Path) -> None:
    # Nodos
    with nodes_out.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["id", "label", "weight"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for n, d in G.nodes(data=True):
            writer.writerow(
                {
                    "id": n,
                    "label": d.get("label", n),
                    "weight": d.get("weight", 1),
                }
            )

    # Aristas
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
        description=(
            "Construye una subred semántica alrededor del campo 'oposición', "
            "usando un conjunto expandido de raíces (conflicto, descalificación, colaboración)."
        )
    )
    parser.add_argument("--nodes", required=True, help="CSV de nodos (crudos o filtrados)")
    parser.add_argument("--edges", required=True, help="CSV de aristas (crudas o filtradas)")
    parser.add_argument(
        "--output_prefix",
        default="results/networks/opposition_expanded_",
        help="Prefijo para los CSV de salida (se añadirán nodes.csv / edges.csv)",
    )
    parser.add_argument(
        "--min_weight",
        type=float,
        default=1.0,
        help="Peso mínimo del nodo para considerarlo dentro del campo oposición",
    )
    parser.add_argument(
        "--roots",
        nargs="*",
        default=None,
        help=(
            "Raíces adicionales o alternativas a usar. "
            "Si no se proporcionan, se usa EXPANDED_ROOTS (conflicto, descalificación, colaboración)."
        ),
    )
    args = parser.parse_args()

    roots = read_roots(args.roots)
    print(f"[INFO] Raíces activas para el campo oposición (total {len(roots)}): {roots}")

    G = load_graph(args.nodes, args.edges)
    print(f"[INFO] Grafo cargado: {G.number_of_nodes()} nodos, {G.number_of_edges()} edges")

    H = build_opposition_subgraph(G, roots=roots, min_weight=args.min_weight)

    nodes_out = Path(args.output_prefix + "nodes.csv")
    edges_out = Path(args.output_prefix + "edges.csv")

    export_graph(H, nodes_out, edges_out)
    print(f"[OUT] Nodos campo oposición: {nodes_out}")
    print(f"[OUT] Aristas campo oposición: {edges_out}")


if __name__ == "__main__":
    main()
