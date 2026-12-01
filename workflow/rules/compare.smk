wildcard_constraints:
    a=r"\d+",
    b=r"\d+"

rule compare_rounds:
    input:
        a=lambda wc: counts_path(wc.a),
        b=lambda wc: counts_path(wc.b)
    output:
        "results/tables/enrichment_{a}_vs_{b}.tsv"
    params:
        min_count=config["compare"]["min_count"],
        pseudocount=config["compare"]["pseudocount"]
    script:
        "../scripts/compare_rounds.py"
