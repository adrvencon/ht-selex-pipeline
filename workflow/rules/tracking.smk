rule read_tracking:
    input:
        expand("results/manual/05_count/{sample}.counts.tsv", sample=SAMPLE_IDS)
    output:
        "results/tables/read_tracking.tsv"
    params:
        samples="config/samples.tsv",
        log_dir="logs"
    script:
        "../scripts/read_tracking.py"
