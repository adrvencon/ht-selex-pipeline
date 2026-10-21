rule trim:
    input:
        "results/manual/02_merge/{sample}.merged.fastq"
    output:
        trimmed="results/manual/03_trim/{sample}.trimmed.fastq",
        untrimmed="results/manual/03_trim/{sample}.untrimmed.fastq"
    params:
        fwd="CCGTGACTTAGGTCCAAG",
        rc_rev="TTGCGCATAAGCCTAACC",
        err=0.12
    threads: 4
    log: "logs/{sample}.trim.log"
    shell:
        "cutadapt -j {threads} -e {params.err} "
        "-a {params.fwd}...{params.rc_rev} "
        "-o {output.trimmed} --untrimmed-output {output.untrimmed} "
        "{input} > {log}"
