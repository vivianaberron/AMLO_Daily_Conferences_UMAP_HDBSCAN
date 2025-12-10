#!/usr/bin/env python3
import argparse
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
import numpy as np

plt.rcParams['figure.figsize'] = (10, 5)
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False


def plot_heatmap(pivot, out_path):
    plt.figure(figsize=(14, 8))
    sns.heatmap(pivot, cmap="mako", linewidths=.3)
    plt.title("Matriz de calor de tópicos")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def plot_opposition(df, out_path):
    opos_cols = [c for c in df.columns if "opos" in c.lower()]
    if not opos_cols:
        print("[WARN] No hay columnas con 'opos' para graficar.")
        return

    plt.figure(figsize=(12, 7))
    for c in opos_cols:
        plt.plot(df["Fecha_Sortable"], df[c], label=c)

    plt.xticks(rotation=90)
    plt.title("Tendencia temporal del campo semántico 'oposición'")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def render_html_report(output_dir, heatmap_png, opos_png, pivot_csv):
    html = f"""
    <html>
    <head><title>Dashboard Semántico</title></head>
    <body>
    <h1>Dashboard Semántico del Discurso</h1>
    <h2>Matriz de tópicos</h2>
    <img src="{heatmap_png}" width="900">
    <h2>Serie temporal oposición</h2>
    <img src="{opos_png}" width="900">
    <h3>Datos crudos</h3>
    <p>CSV: {pivot_csv}</p>
    </body>
    </html>
    """
    Path(output_dir / "semantic_dashboard.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Dashboard analítico semántico")
    parser.add_argument("--matrix", required=True,
                        help="matriz_frecuencia_topicos.csv")
    parser.add_argument("--output_dir", default="results/dashboard/")
    args = parser.parse_args()

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.matrix)

    heat_png = out / "heatmap_topicos.png"
    opos_png = out / "tendencia_oposicion.png"

    # construir heatmap completo
    pivot = df.set_index("Fecha_Sortable")
    plot_heatmap(pivot, heat_png)
    plot_opposition(df, opos_png)

    render_html_report(out, heat_png.name, opos_png.name, args.matrix)

    print("[DONE] Dashboard generado en:", out)


if __name__ == "__main__":
    main()
