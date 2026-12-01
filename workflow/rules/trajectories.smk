rule trajectories:
    input:
        expand("results/manual/05_count/{sample}.counts.tsv", sample=SAMPLE_IDS)
    output:
        table="results/tables/trajectories.tsv",
        long="results/tables/trajectories_long.tsv",
        summary="results/tables/trajectories_summary.tsv",
        gainers="results/tables/trajectory_gainers.tsv",
        losers="results/tables/trajectory_losers.tsv"
    params:
        samples="config/samples.tsv",
        count_dir="results/manual/05_count",
        min_count=config["trajectory"]["min_count"],
        pseudocount=config["trajectory"]["pseudocount"],
        min_rounds=config["trajectory"]["min_rounds"],
        trend_slope=config["trajectory"]["trend_slope"],
        spearman_min=config["trajectory"]["spearman_min"],
        top_n=config["trajectory"]["top_n"]
    script:
        "../scripts/trajectories.py"


rule plot_trajectories:
    input:
        table="results/tables/trajectories.tsv",
        long="results/tables/trajectories_long.tsv"
    output:
        gainers="results/figures/trajectories_gainers.png",
        losers="results/figures/trajectories_losers.png",
        heatmap="results/figures/trajectories_heatmap.png"
    params:
        top_n=config["trajectory"]["top_n"]
    script:
        "../scripts/plot_trajectories.py"
