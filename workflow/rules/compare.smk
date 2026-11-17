rule compare_rounds:
    input:
        "results/tables/counts_long.tsv"
    output:
        f"results/tables/enrichment_{config['compare']['round_a']}_vs_{config['compare']['round_b']}.tsv"
    params:
        round_a=config["compare"]["round_a"],
        round_b=config["compare"]["round_b"],
        min_count=config["compare"]["min_count"],
        pseudocount=config["compare"]["pseudocount"]
    script:
        "../scripts/compare_rounds.py"
