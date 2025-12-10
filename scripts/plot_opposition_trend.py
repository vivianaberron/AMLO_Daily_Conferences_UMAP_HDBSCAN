import argparse
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Grafica la serie temporal del campo semántico de oposición."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Ruta a serie_oposicion.csv (generado por opposition_timeseries.py)",
    )
    parser.add_argument(
        "--output",
        default="results/trends/opposition_plot.png",
        help="Ruta del archivo PNG de salida.",
    )
    args = parser.parse_args()

    df = pd.read_csv(args.input)

    if "Fecha_Sortable" not in df.columns or "Porcentaje_Oposicion_Total" not in df.columns:
        print("[ERROR] El CSV no tiene las columnas esperadas: 'Fecha_Sortable' y 'Porcentaje_Oposicion_Total'.")
        print("Verifica que estés pasando la serie generada por opposition_timeseries.py.")
        return

    x = df["Fecha_Sortable"]
    y = df["Porcentaje_Oposicion_Total"]

    plt.figure(figsize=(12, 7))
    plt.plot(x, y, marker="o")
    plt.xticks(rotation=90)
    plt.xlabel("Mes (Fecha_Sortable)")
    plt.ylabel("Porcentaje total de tópicos de oposición")
    plt.title("Evolución temporal del campo semántico 'oposición'")
    plt.tight_layout()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path)
    plt.close()

    print(f"[OUT] Gráfica guardada en: {out_path}")


if __name__ == "__main__":
    main()
