import argparse
import os
import matplotlib.pyplot as plt
import pandas as pd

def parseStatsFile(filename):
    columns = [
        "type",           
        "lzw_memoryDict", 
        "lzw_wordsAdded", 
        "totalTime",      
        "mode",           
        "limSizeCode",    
        "originalSize",   
        "compressedSize", 
        "compressionRatio"
    ]

    data = []
    with open(filename, 'r') as file:
        for line in file:
            values = list(map(float, line.strip().split()))
            data.append(values)

    df = pd.DataFrame(data, columns=columns)
    df["type"] = df["type"].astype(int)
    df["mode"] = df["mode"].astype(int)
    df["limSizeCode"] = df["limSizeCode"].astype(int)
    df["originalSize"] = df["originalSize"].astype(int)
    df["compressedSize"] = df["compressedSize"].astype(int)
    df["lzw_wordsAdded"] = df["lzw_wordsAdded"].astype(int)

    df["type"] = df["type"].map({1: "Compression", 0: "Decompression"})
    df["mode"] = df["mode"].map({1: "Variable", 0: "Fixed"})

    df['sizeCategory'] = pd.cut(df['originalSize'], bins=[0, 1e6, 1e7, float('inf')], 
                                labels=['Small', 'Medium', 'Large'])
    
    dec = df["type"] == "Decompression"
    df.loc[dec, ["originalSize", "compressedSize", "compressionRatio"]] = None
    return df

def plot_results(dataframe):
    
    output_dir = "plots"
    os.makedirs(output_dir, exist_ok=True)

    # Compression ratio distribution broken down by file size category
    fig, ax = plt.subplots(figsize=(10, 6))

    compression_df = dataframe[dataframe["type"] == "Compression"].dropna(subset=["compressionRatio"])
    ratios_by_size = {
        str(category): group["compressionRatio"].to_numpy()
        for category, group in compression_df.groupby("sizeCategory", observed=True)
    }
    if ratios_by_size:
        ax.hist(list(ratios_by_size.values()), bins=20, histtype="stepfilled", alpha=0.6, label=list(ratios_by_size))
        ax.legend(title="File Size Category")

    ax.set_title("Compression Ratio Distribution by File Size Category")
    ax.set_xlabel("Compression Ratio (compressed size / original size)")
    ax.set_ylabel("Number of Compression Runs")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(f"{output_dir}/compression_ratio_by_size_category.png")
    plt.close()

    
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gera um histograma das razões de compressão")
    parser.add_argument("stats_file", nargs="?", default="stats.txt", help="Arquivo de estatísticas (padrão: stats.txt)")
    args = parser.parse_args()
    plot_results(parseStatsFile(args.stats_file))
