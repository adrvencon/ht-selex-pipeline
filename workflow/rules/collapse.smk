rule collapse:
    input:
        "results/manual/04_filter/{sample}.filtered.fastq"
    output:
        fasta="results/manual/05_count/{sample}.unique.fasta",
        counts="results/manual/05_count/{sample}.counts.tsv"
    params:
        tmp="results/manual/05_count/{sample}.filtered.fasta"
    log: "logs/{sample}.derep.log"
    shell:
        "seqkit fq2fa {input} -o {params.tmp} && "
        "vsearch --derep_fulllength {params.tmp} --sizeout --fasta_width 0 "
        "--output {output.fasta} --log {log} && "
        "awk -F'size=' '/^>/{{c=$2; next}} {{print $0\"\\t\"c}}' {output.fasta} > {output.counts} && "
        "rm {params.tmp}"
