import argparse
import numpy as np
import pandas as pd

def load_counts(path):
    df = pd.read_csv(path, sep="\t", header=None, names=["sequence", "count"],
                     dtype={"sequence": str, "count": np.int64}).set_index("sequence")
    return df, int(df["count"].sum())

def compare(path_a, path_b, min_count=10, pseudocount=1):
    a, tot_a = load_counts(path_a)
    b, tot_b = load_counts(path_b)
    df = a[["count"]].join(b[["count"]], how="outer", lsuffix="_a", rsuffix="_b").fillna(0)
    df["count_a"] = df["count_a"].astype(int)
    df["count_b"] = df["count_b"].astype(int)
    df["rpm_a"] = df["count_a"] / tot_a * 1e6
    df["rpm_b"] = df["count_b"] / tot_b * 1e6
    df["log2fc"] = np.log2(((df["count_b"] + pseudocount) / tot_b) /
                           ((df["count_a"] + pseudocount) / tot_a))
    df["absent_a"] = df["count_a"] == 0
    df = df[df[["count_a", "count_b"]].max(axis=1) >= min_count]
    return df.reset_index().sort_values(["log2fc", "count_b", "sequence"], ascending=[False, False, True])

if "snakemake" in globals():
    sm = snakemake
    compare(sm.input.a, sm.input.b, sm.params.min_count, sm.params.pseudocount).to_csv(
        sm.output[0], sep="\t", index=False)
elif __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-count", type=int, default=10)
    ap.add_argument("--pseudocount", type=float, default=1)
    args = ap.parse_args()
    compare(args.a, args.b, args.min_count, args.pseudocount).to_csv(args.out, sep="\t", index=False)