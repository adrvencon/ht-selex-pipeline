rule filter_reads:
    input:
        "results/manual/03_trim/{sample}.trimmed.fastq"
    output:
        filtered="results/manual/04_filter/{sample}.filtered.fastq",
        too_short="results/manual/04_filter/{sample}.too_short.fastq",
        too_long="results/manual/04_filter/{sample}.too_long.fastq"
    params:
        min_len=config["filter"]["min_len"],
        max_len=config["filter"]["max_len"],
        max_n=config["filter"]["max_n"]
    threads: 4
    log: "logs/{sample}.filter.log"
    shell:
        "cutadapt -j {threads} -m {params.min_len} -M {params.max_len} --max-n {params.max_n} "
        "--too-short-output {output.too_short} --too-long-output {output.too_long} "
        "-o {output.filtered} {input} > {log}"
