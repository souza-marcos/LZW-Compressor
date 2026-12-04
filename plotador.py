from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from scriptPlot import parseStatsFile


def compression_ratios():
    data_dir = Path(__file__).resolve().parent / "plots" / "data"
    source_files = {"Bin": "stats_bin.txt", "Images": "stats_images.txt", "Text": "stats_texto.txt"}
    ratios = {}
    for category, filename in source_files.items():
        stats = parseStatsFile(data_dir / filename)
        ratios[category] = stats.loc[stats["type"] == "Compression", "compressionRatio"].dropna().reset_index(drop=True)
    return pd.DataFrame(ratios)


def plot_ratios(ratios, output_dir):
    fig, ax = plt.subplots()
    ratios.mean().plot.bar(ax=ax, color="steelblue", rot=0)
    ax.set(title="Médias das taxas de compressão", xlabel="Tipo de arquivo", ylabel="Taxa de compressão")
    fig.savefig(output_dir / "grafico_taxas_compressao.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots()
    sns.boxplot(data=ratios, color="steelblue", ax=ax)
    ax.set(title="Distribuição das taxas de compressão", xlabel="Tipo de arquivo", ylabel="Taxa de compressão")
    fig.savefig(output_dir / "intervalos_taxas_compressao.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_ratios(compression_ratios(), Path.cwd())
