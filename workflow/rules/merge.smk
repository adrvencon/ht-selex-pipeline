rule merge:
    input:
        r1="data/raw/{sample}_R1_001.fastq.gz",
        r2="data/raw/{sample}_R2_001.fastq.gz"
    output:
        merged="results/manual/02_merge/{sample}.merged.fastq",
        nm1="results/manual/02_merge/{sample}.notmerged_R1.fastq",
        nm2="results/manual/02_merge/{sample}.notmerged_R2.fastq"
    params:
        minovlen=15,
        maxdiffs=5
    threads: 4
    log: "logs/{sample}.merge.log"
    shell:
        "vsearch --fastq_mergepairs {input.r1} --reverse {input.r2} "
        "--fastq_minovlen {params.minovlen} --fastq_maxdiffs {params.maxdiffs} --fastq_allowmergestagger "
        "--fastqout {output.merged} "
        "--fastqout_notmerged_fwd {output.nm1} --fastqout_notmerged_rev {output.nm2} "
        "--threads {threads} --log {log}"
