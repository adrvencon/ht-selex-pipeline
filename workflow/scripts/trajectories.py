import argparse
import os

import numpy as np
import pandas as pd

CATEGORIES = ["rising", "falling", "transient", "stable", "sporadic"]

def load_counts(path):
    return pd.read_csv(path, sep="\t", header=None, names=["sequence", "count"],
                       dtype={"sequence": str, "count": np.int64})

def _empty(rounds):
    cols = ["id", "sequence", "category", "n_rounds_detected", "first_round_detected",
            "last_round_detected", "peak_round", "peak_rpm", "slope_log2rpm_per_round",
            "spearman", "log2fc_first_last"]
    cols += [f"count_r{r}" for r in rounds] + [f"rpm_r{r}" for r in rounds]
    wide = pd.DataFrame(columns=cols)
    long = pd.DataFrame(columns=["id", "sequence", "round", "count", "rpm", "log2rpm", "rank", "category"])
    summary = pd.DataFrame({"category": CATEGORIES, "n_sequences": 0})
    return {"wide": wide, "long": long, "summary": summary, "gainers": wide.copy(), "losers": wide.copy()}

def compute(round_files, min_count=10, pseudocount=1.0, min_rounds=3,
            trend_slope=0.25, spearman_min=0.5, top_n=20, total_reads=None):

    rounds = sorted(int(r) for r in round_files)
    n = len(rounds)

    totals, sorted_counts, tracked = {}, {}, set()
    for r in rounds:
        df = load_counts(round_files[r])
        totals[r] = int(df["count"].sum())
        sorted_counts[r] = np.sort(df["count"].to_numpy())
        tracked.update(df.loc[df["count"] >= min_count, "sequence"].tolist())
    tracked = sorted(tracked)
    if total_reads is not None:
        totals.update({int(k): int(v) for k, v in total_reads.items()})
    if not tracked:
        return _empty(rounds)

    idx = pd.Index(tracked, name="sequence")
    mat = pd.DataFrame(0, index=idx, columns=rounds, dtype=np.int64)
    wanted = set(tracked)
    for r in rounds:
        df = load_counts(round_files[r])
        sub = df[df["sequence"].isin(wanted)].set_index("sequence")["count"]
        mat.loc[sub.index, r] = sub.to_numpy()

    tot = pd.Series(totals)
    rpm = mat.div(tot, axis=1) * 1e6
    log2rpm = np.log2((mat + pseudocount).div(tot, axis=1) * 1e6)

    x = np.array(rounds, dtype=float)
    xc = x - x.mean()
    denom = float((xc ** 2).sum())
    slope = (log2rpm.to_numpy() @ xc) / denom if denom > 0 else np.zeros(len(mat))

    ranks_row = rpm.rank(axis=1, method="average").to_numpy()
    rx = np.arange(1, n + 1, dtype=float)
    rrc = ranks_row - ranks_row.mean(axis=1, keepdims=True)
    rxc = rx - rx.mean()
    num = rrc @ rxc
    den = np.sqrt((rrc ** 2).sum(axis=1) * (rxc ** 2).sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        spearman = np.where(den > 0, num / den, np.nan)

    det = mat > 0
    n_det = det.sum(axis=1).to_numpy()
    first_det = det.idxmax(axis=1)
    last_det = det.iloc[:, ::-1].idxmax(axis=1)
    peak_round = rpm.idxmax(axis=1)
    peak_rpm = rpm.max(axis=1)
    first_r, last_r = rounds[0], rounds[-1]
    log2fc = (log2rpm[last_r] - log2rpm[first_r]).to_numpy()

    k = min(min_rounds, n)
    end_max = np.maximum(rpm[first_r].to_numpy(), rpm[last_r].to_numpy())
    cond_sporadic = n_det < k
    cond_rising = (slope >= trend_slope) & (spearman >= spearman_min)
    cond_falling = (slope <= -trend_slope) & (spearman <= -spearman_min)
    cond_transient = (~peak_round.isin([first_r, last_r]).to_numpy()) & (peak_rpm.to_numpy() >= 2 * end_max)
    category = np.select([cond_sporadic, cond_rising, cond_falling, cond_transient],
                         ["sporadic", "rising", "falling", "transient"], default="stable")

    order = np.lexsort((np.array(tracked), -peak_rpm.to_numpy()))
    ids = np.empty(len(tracked), dtype=object)
    ids[order] = [f"T{i + 1:04d}" for i in range(len(tracked))]

    wide = pd.DataFrame({
        "id": ids, "sequence": idx.to_numpy(), "category": category,
        "n_rounds_detected": n_det,
        "first_round_detected": first_det.to_numpy(), "last_round_detected": last_det.to_numpy(),
        "peak_round": peak_round.to_numpy(), "peak_rpm": peak_rpm.to_numpy().round(4),
        "slope_log2rpm_per_round": np.round(slope, 4), "spearman": np.round(spearman, 4),
        "log2fc_first_last": np.round(log2fc, 4)})
    for r in rounds:
        wide[f"count_r{r}"] = mat[r].to_numpy()
    for r in rounds:
        wide[f"rpm_r{r}"] = rpm[r].to_numpy().round(4)
    wide = wide.sort_values("id").reset_index(drop=True)

    rank = pd.DataFrame(index=idx, columns=rounds, dtype=float)
    for r in rounds:
        sc, c = sorted_counts[r], mat[r].to_numpy()
        rk = len(sc) - np.searchsorted(sc, c, side="right") + 1
        rank[r] = np.where(c > 0, rk, np.nan)

    parts = []
    for r in rounds:
        parts.append(pd.DataFrame({
            "id": ids, "sequence": idx.to_numpy(), "round": r, "count": mat[r].to_numpy(),
            "rpm": rpm[r].to_numpy().round(4), "log2rpm": log2rpm[r].to_numpy().round(4),
            "rank": rank[r].to_numpy(), "category": category}))
    long = pd.concat(parts, ignore_index=True).sort_values(["id", "round"]).reset_index(drop=True)

    summary = (pd.Series(category).value_counts().reindex(CATEGORIES, fill_value=0)
               .rename_axis("category").reset_index(name="n_sequences"))

    gainers = (wide[wide["category"] == "rising"]
               .sort_values(["slope_log2rpm_per_round", "peak_rpm"], ascending=[False, False]).head(top_n))
    losers = (wide[wide["category"] == "falling"]
              .sort_values(["slope_log2rpm_per_round", "peak_rpm"], ascending=[True, False]).head(top_n))
    return {"wide": wide, "long": long, "summary": summary, "gainers": gainers, "losers": losers}

def write_outputs(res, paths):
    res["wide"].to_csv(paths["table"], sep="\t", index=False)
    res["long"].to_csv(paths["long"], sep="\t", index=False)
    res["summary"].to_csv(paths["summary"], sep="\t", index=False)
    res["gainers"].to_csv(paths["gainers"], sep="\t", index=False)
    res["losers"].to_csv(paths["losers"], sep="\t", index=False)

def files_from_samples(samples_tsv, count_dir):
    samples = pd.read_csv(samples_tsv, sep="\t", dtype={"sample": str})
    return {int(r): os.path.join(count_dir, f"{s}.counts.tsv")
            for s, r in zip(samples["sample"], samples["round"])}

if "snakemake" in globals():
    sm = snakemake
    p = sm.params
    result = compute(files_from_samples(p.samples, p.count_dir), min_count=p.min_count,
                     pseudocount=p.pseudocount, min_rounds=p.min_rounds, trend_slope=p.trend_slope,
                     spearman_min=p.spearman_min, top_n=p.top_n)
    write_outputs(result, {"table": sm.output.table, "long": sm.output.long, "summary": sm.output.summary,
                           "gainers": sm.output.gainers, "losers": sm.output.losers})
elif __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--count-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--min-count", type=int, default=10)
    ap.add_argument("--pseudocount", type=float, default=1.0)
    ap.add_argument("--min-rounds", type=int, default=3)
    ap.add_argument("--trend-slope", type=float, default=0.25)
    ap.add_argument("--spearman-min", type=float, default=0.5)
    ap.add_argument("--top-n", type=int, default=20)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    result = compute(files_from_samples(a.samples, a.count_dir), a.min_count, a.pseudocount,
                     a.min_rounds, a.trend_slope, a.spearman_min, a.top_n)
    write_outputs(result, {k: os.path.join(a.out_dir, v) for k, v in {
        "table": "trajectories.tsv", "long": "trajectories_long.tsv", "summary": "trajectories_summary.tsv",
        "gainers": "trajectory_gainers.tsv", "losers": "trajectory_losers.tsv"}.items()})
