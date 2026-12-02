"""Figura 2 del informe EFT: volumen vs. popularidad por género (solo películas).

Usa la misma regla de negocio que el dashboard: popularidad ponderada por 1/n géneros
del título (columnas `popularidad_x_peso` y `peso` de la tabla título × género).
Se consideran solo géneros con al menos 100 películas.

Ejecutar desde la carpeta del proyecto:
    python src/figura_volumen_vs_popularidad.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "looker" / "streamview_generos_looker.csv"
OUT = ROOT / "images" / "informe" / "comparacion_volumen_vs_popularidad_ponderado.png"

PINK, GREY, TEXT = "#FF3D8B", "#B5B5B5", "#222222"


def es(v: float, dec: int = 1) -> str:
    """Formato numérico chileno: punto de miles y coma decimal."""
    return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> None:
    df = pd.read_csv(SRC)
    mov = df[(df["content_type"] == "Movie") & ~df["genero"].isin(["Unknown", "Sin género"])]
    g = mov.groupby("genero").agg(
        pop_w=("popularidad_x_peso", "sum"), peso=("peso", "sum"), titulos=("content_key", "nunique")
    )
    g = g[g["titulos"] >= 100]
    g["popularidad"] = g["pop_w"] / g["peso"]

    top_pop = g.sort_values("popularidad", ascending=False).head(10)
    top_vol = g.sort_values("titulos", ascending=False).head(10)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    for ax, data, col, xlabel, fmt in [
        (axes[0], top_pop, "popularidad", "Popularidad promedio (ponderada 1/n géneros)", 1),
        (axes[1], top_vol, "titulos", "Cantidad de películas", 0),
    ]:
        data = data.iloc[::-1]
        highlight = {"Adventure", "Drama"}  # los dos géneros que cuenta la historia
        colors = [PINK if gen in highlight else GREY for gen in data.index]
        bars = ax.barh(data.index, data[col], color=colors)
        for b, v in zip(bars, data[col]):
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2, " " + es(v, fmt),
                    va="center", fontsize=10, color=TEXT)
        ax.set_xlabel(xlabel, color=TEXT)
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=TEXT)
    axes[0].set_title("Top 10 en popularidad", fontsize=12, fontweight="bold", color=TEXT)
    axes[1].set_title("Top 10 en cantidad de películas", fontsize=12, fontweight="bold", color=TEXT)
    drama, adv = g.loc["Drama"], g.loc["Adventure"]
    fig.suptitle(
        f"Drama lidera en volumen ({es(drama.titulos, 0)} películas) pero no en popularidad: "
        f"Adventure {es(adv.popularidad)} vs. Drama {es(drama.popularidad)}",
        fontsize=13, fontweight="bold", color=TEXT,
    )
    fig.text(0.01, 0.01, "Fuente: streamview_generos_looker.csv · solo películas · géneros con al menos 100 títulos.",
             fontsize=9, color="#666666")
    plt.tight_layout(rect=(0, 0.03, 1, 0.94))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUT, dpi=150)
    print(f"Figura guardada en {OUT}")
    print(g.sort_values("popularidad", ascending=False).head(10).round(2))


if __name__ == "__main__":
    main()
