import pandas as pd

SAMPLES = pd.read_csv("config/samples.tsv", sep="\t")

rule counts_long:
    input:
        expand("results/manual/05_count/{sample}.counts.tsv", sample=SAMPLES["sample"])
    output:
        "results/tables/counts_long.tsv"
    params:
        samples="config/samples.tsv"
    script:
        "../scripts/build_counts_long.py"
