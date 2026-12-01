import argparse
import os
import re
import pandas as pd

def _int(text):
    return int(text.replace(",", ""))

def _find(pattern, text, group=1):
    m = re.search(pattern, text, flags=re.M)
    return _int(m.group(group)) if m else None

def _read(path):
    return open(path, encoding="utf8", errors="replace").read() if os.path.exists(path) else ""

def parse_sample(sample, log_dir):
    merge = _read(os.path.join(log_dir, f"{sample}.merge.log"))
    trim = _read(os.path.join(log_dir, f"{sample}.trim.log"))
    filt = _read(os.path.join(log_dir, f"{sample}.filter.log"))
    derep = _read(os.path.join(log_dir, f"{sample}.derep.log"))
    out = {
        "pairs": _find(r"^\s*([\d,]+)\s+Pairs", merge),
        "merged": _find(r"^\s*([\d,]+)\s+Merged", merge),
        "with_primers": _find(r"Reads with adapters:\s+([\d,]+)", trim),
        "untrimmed": _find(r"Reads discarded as untrimmed:\s+([\d,]+)", trim),
        "too_short": _find(r"Reads that were too short:\s+([\d,]+)", filt),
        "too_long": _find(r"Reads that were too long:\s+([\d,]+)", filt),
        "with_n": _find(r"Reads with too many N:\s+([\d,]+)", filt),
        "filtered": _find(r"Reads written \(passing filters\):\s+([\d,]+)", filt),
        "distinct": _find(r"^\s*([\d,]+) unique sequences", derep),
        "max_count": _find(r"unique sequences, avg cluster [\d.]+, median \d+, max ([\d,]+)", derep),
        "median_count": _find(r"unique sequences, avg cluster [\d.]+, median ([\d,]+)", derep),
    }
    if out["pairs"] and out["merged"] is not None:
        out["not_merged"] = out["pairs"] - out["merged"]
    else:
        out["not_merged"] = None
    return out

def build_table(samples, log_dir):
    rows = []
    for s, r in zip(samples["sample"], samples["round"]):
        d = parse_sample(s, log_dir)
        d.update({"sample": s, "round": int(r)})
        if d["pairs"] and d["filtered"] is not None:
            d["filtered_pct_of_pairs"] = round(100 * d["filtered"] / d["pairs"], 2)
        else:
            d["filtered_pct_of_pairs"] = None
        rows.append(d)
    cols = ["sample", "round", "pairs", "merged", "not_merged", "with_primers", "untrimmed",
            "too_short", "too_long", "with_n", "filtered", "filtered_pct_of_pairs",
            "distinct", "max_count", "median_count"]
    return pd.DataFrame(rows)[cols].sort_values("round").reset_index(drop=True)

if "snakemake" in globals():
    sm = snakemake
    samples = pd.read_csv(sm.params.samples, sep="\t", dtype={"sample": str})
    build_table(samples, sm.params.log_dir).to_csv(sm.output[0], sep="\t", index=False)
elif __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--log-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    samples = pd.read_csv(a.samples, sep="\t", dtype={"sample": str})
    build_table(samples, a.log_dir).to_csv(a.out, sep="\t", index=False)
