import numpy as np
import pandas as pd

p = snakemake.params
long = pd.read_csv(snakemake.input[0], sep="\t")
a = long[long["round"] == p.round_a].set_index("sequence")
b = long[long["round"] == p.round_b].set_index("sequence")
tot_a, tot_b = a["total_reads"].iloc[0], b["total_reads"].iloc[0]

df = a[["count"]].join(b[["count"]], how="outer", lsuffix="_a", rsuffix="_b").fillna(0)
df["count_a"] = df["count_a"].astype(int)
df["count_b"] = df["count_b"].astype(int)
df["rpm_a"] = df["count_a"] / tot_a * 1e6
df["rpm_b"] = df["count_b"] / tot_b * 1e6
df["log2fc"] = np.log2(((df["count_b"] + p.pseudocount) / tot_b) /
                       ((df["count_a"] + p.pseudocount) / tot_a))
df["absent_a"] = df["count_a"] == 0
df = df[df[["count_a", "count_b"]].max(axis=1) >= p.min_count]
df = df.reset_index().sort_values(["log2fc", "count_b", "sequence"], ascending=[False, False, True])
df.to_csv(snakemake.output[0], sep="\t", index=False)
