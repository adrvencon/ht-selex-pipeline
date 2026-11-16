import pandas as pd

samples = pd.read_csv(snakemake.params.samples, sep="\t")
frames = []
for _, row in samples.iterrows():
    path = f"results/manual/05_count/{row['sample']}.counts.tsv"
    df = pd.read_csv(path, sep="\t", header=None, names=["sequence", "count"])
    total = df["count"].sum()
    df["sample"] = row["sample"]
    df["round"] = row["round"]
    df["total_reads"] = total
    df["rpm"] = df["count"] / total * 1e6
    frames.append(df)

long = pd.concat(frames, ignore_index=True)
long = long[["sequence", "sample", "round", "count", "total_reads", "rpm"]]
long = long.sort_values(["round", "count"], ascending=[True, False])
long.to_csv(snakemake.output[0], sep="\t", index=False)
