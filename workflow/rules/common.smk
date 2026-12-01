import pandas as pd

samples = pd.read_csv("config/samples.tsv", sep="\t", dtype={"sample": str})

def _check_samples(df):
    errors = []
    for col in ("sample", "round"):
        if col not in df.columns:
            errors.append(f"falta la columna '{col}'")
    if errors:
        raise ValueError("config/samples.tsv no es válido: " + "; ".join(errors))
    if df["sample"].duplicated().any():
        errors.append("muestras repetidas: " + ", ".join(sorted(set(df.loc[df["sample"].duplicated(), "sample"]))))
    try:
        rounds = df["round"].astype(int)
    except (ValueError, TypeError):
        errors.append("la columna 'round' debe contener números enteros")
    else:
        if rounds.duplicated().any():
            errors.append("rondas repetidas: " + ", ".join(map(str, sorted(set(rounds[rounds.duplicated()])))))
    if errors:
        raise ValueError("config/samples.tsv no es válido: " + "; ".join(errors))

_check_samples(samples)
samples["round"] = samples["round"].astype(int)
samples = samples.sort_values("round").set_index("sample", drop=False)
SAMPLE_IDS = list(samples.index)
ROUNDS = list(samples["round"])
ROUND_TO_SAMPLE = {int(r): s for s, r in samples["round"].items()}

def counts_path(rnd):
    return f"results/manual/05_count/{ROUND_TO_SAMPLE[int(rnd)]}.counts.tsv"

def sample_param(sample, column, default):
    """Valor de una columna opcional de samples.tsv para una muestra; si falta, el valor por defecto."""
    if column in samples.columns:
        v = samples.loc[sample, column]
        if pd.notna(v) and str(v).strip() != "":
            return str(v).strip()
    return default

def _resolve_pairs(cfg):
    pairs = cfg["compare"]["pairs"]
    if pairs == "consecutive":
        pairs = [[a, b] for a, b in zip(ROUNDS[:-1], ROUNDS[1:])]
        if len(ROUNDS) > 2:
            pairs.append([ROUNDS[0], ROUNDS[-1]])
    pairs = [[int(a), int(b)] for a, b in pairs]
    missing = sorted({r for p in pairs for r in p} - set(ROUNDS))
    if missing:
        raise ValueError(f"config.yaml pide comparar las rondas {missing}, que no están en config/samples.tsv")
    return pairs

PAIRS = _resolve_pairs(config)
PAIR_A = [p[0] for p in PAIRS]
PAIR_B = [p[1] for p in PAIRS]
