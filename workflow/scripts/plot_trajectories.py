import argparse
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CAT_ES = {"rising": "sube", "falling": "baja", "transient": "pico",
          "stable": "estable", "sporadic": "esporádica"}

def _clean(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

def lines(long, ids, title, path):
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    if len(ids) == 0:
        ax.text(0.5, 0.5, "Sin secuencias en esta categoría", ha="center", va="center",
                transform=ax.transAxes, fontsize=9, color="#555555")
        ax.set_axis_off()
    else:
        cmap = plt.get_cmap("tab20")
        for i, sid in enumerate(ids):
            d = long[long["id"] == sid].sort_values("round")
            ax.plot(d["round"], d["log2rpm"], marker="o", ms=3, lw=1.2, color=cmap(i % 20), label=sid)
        ax.set_xlabel("Ronda", fontsize=8)
        ax.set_ylabel("log2 (RPM + pseudoconteo)", fontsize=8)
        ax.set_xticks(sorted(long["round"].unique()))
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=5.5, ncol=2, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
        _clean(ax)
    ax.set_title(title, fontsize=9)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

def heatmap(long, wide, n_rows, path):
    fig, ax = plt.subplots(figsize=(6.4, max(2.5, 0.16 * min(n_rows, max(len(wide), 1)) + 1.2)), dpi=200)
    if len(wide) == 0:
        ax.text(0.5, 0.5, "Sin secuencias seguidas", ha="center", va="center",
                transform=ax.transAxes, fontsize=9, color="#555555")
        ax.set_axis_off()
    else:
        sel = wide.sort_values("peak_rpm", ascending=False).head(n_rows)
        sel = sel.sort_values(["peak_round", "slope_log2rpm_per_round"], ascending=[True, False])
        rounds = sorted(long["round"].unique())
        m = (long[long["id"].isin(sel["id"])].pivot(index="id", columns="round", values="log2rpm")
             .loc[sel["id"], rounds])
        im = ax.imshow(m.to_numpy(), aspect="auto", cmap="viridis")
        ax.set_xticks(range(len(rounds)))
        ax.set_xticklabels(rounds, fontsize=7)
        ax.set_yticks(range(len(m)))
        ax.set_yticklabels([f"{i} ({CAT_ES[c]})" for i, c in zip(sel["id"], sel["category"])], fontsize=5.5)
        ax.set_xlabel("Ronda", fontsize=8)
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.set_label("log2 (RPM + pseudoconteo)", fontsize=7)
        cb.ax.tick_params(labelsize=6)
    ax.set_title("Secuencias más abundantes, ordenadas por la ronda de su máximo", fontsize=9)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

def make_figures(wide, long, top_n, paths):
    gain = (wide[wide["category"] == "rising"]
            .sort_values(["slope_log2rpm_per_round", "peak_rpm"], ascending=[False, False]).head(top_n))
    lose = (wide[wide["category"] == "falling"]
            .sort_values(["slope_log2rpm_per_round", "peak_rpm"], ascending=[True, False]).head(top_n))
    lines(long, list(gain["id"]), "Secuencias que ganan relevancia", paths["gainers"])
    lines(long, list(lose["id"]), "Secuencias que pierden relevancia", paths["losers"])
    heatmap(long, wide, 2 * top_n, paths["heatmap"])

if "snakemake" in globals():
    sm = snakemake
    make_figures(pd.read_csv(sm.input.table, sep="\t"), pd.read_csv(sm.input.long, sep="\t"),
                 int(sm.params.top_n),
                 {"gainers": sm.output.gainers, "losers": sm.output.losers, "heatmap": sm.output.heatmap})
elif __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True)
    ap.add_argument("--long", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--top-n", type=int, default=20)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    make_figures(pd.read_csv(a.table, sep="\t"), pd.read_csv(a.long, sep="\t"), a.top_n,
                 {"gainers": os.path.join(a.out_dir, "trajectories_gainers.png"),
                  "losers": os.path.join(a.out_dir, "trajectories_losers.png"),
                  "heatmap": os.path.join(a.out_dir, "trajectories_heatmap.png")})
