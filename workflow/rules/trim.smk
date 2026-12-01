rule trim:
    input:
        "results/manual/02_merge/{sample}.merged.fastq"
    output:
        trimmed="results/manual/03_trim/{sample}.trimmed.fastq",
        untrimmed="results/manual/03_trim/{sample}.untrimmed.fastq"
    params:
        fwd=lambda wc: sample_param(wc.sample, "fwd", config["trim"]["fwd"]),
        rc_rev=lambda wc: sample_param(wc.sample, "rc_rev", config["trim"]["rc_rev"]),
        err=config["trim"]["error_rate"]
    threads: 4
    log: "logs/{sample}.trim.log"
    shell:
        "cutadapt -j {threads} -e {params.err} "
        "-a {params.fwd}...{params.rc_rev} "
        "-o {output.trimmed} --untrimmed-output {output.untrimmed} "
        "{input} > {log}"
