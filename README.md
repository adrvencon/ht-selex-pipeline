<h1 align="center">Aptámeros TURBO</h1>
<p align="center"><b>Pipeline de análisis de HT-SELEX</b></p>

<p align="center">
  <img alt="Snakemake" src="https://img.shields.io/badge/snakemake-9.24-039475">
  <img alt="conda" src="https://img.shields.io/badge/entorno-conda-44A833">
  <img alt="Plataforma" src="https://img.shields.io/badge/plataforma-linux-lightgrey">
</p>

Pipeline reproducible para analizar datos de secuenciación masiva (NGS) de un SELEX de aptámeros. El análisis parte de los FASTQ de cada ronda y llega a una tabla de recuentos normalizados y a una lista de secuencias enriquecidas entre dos rondas.

## Contenido

- [Contenido](#contenido)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Pasos del pipeline](#pasos-del-pipeline)
- [Parámetros](#parámetros)
- [Tablas de salida](#tablas-de-salida)
- [Añadir rondas](#añadir-rondas)
- [Estructura](#estructura)

## Requisitos

- Linux.
- conda o mamba. Las versiones de las herramientas están fijadas en `environment.yml`.

## Instalación

```bash
mamba env create -f environment.yml
conda activate aptamers
```

## Uso

1. Copiar los FASTQ de cada librería a `data/raw/`, con los nombres `{muestra}_R1_001.fastq.gz` y `{muestra}_R2_001.fastq.gz`.
2. Añadir una línea por librería a `config/samples.tsv`. El nombre de la muestra debe coincidir con el prefijo de los archivos:

   ```text
   sample          round
   APT4-03_S3      7
   APT4-04_S4      10
   ```

3. Revisar los parámetros en `config/config.yaml` (ver [Parámetros](#parámetros)).
4. Simular y ejecutar:

   ```bash
   snakemake -s workflow/Snakefile -n      # simulacro: muestra qué se ejecutaría
   snakemake -s workflow/Snakefile -c4     # ejecución con 4 núcleos
   ```

> [!NOTE]
> Los comandos se lanzan siempre desde la raíz del proyecto. El objetivo por defecto (`rule all`) genera la comparación entre las dos rondas indicadas en `compare` dentro de `config.yaml`.

## Pasos del pipeline

```mermaid
flowchart LR
    A["FASTQ
    R1 y R2"] --> B["merge
    vsearch"]
    B --> C["trim
    cutadapt"]
    C --> D["filter_reads
    cutadapt"]
    D --> E["collapse
    vsearch"]
    E --> F["counts_long
    pandas"]
    F --> G["compare_rounds
    pandas"]
    G --> H[("enrichment
    a vs b")]
```

| Paso | Regla | Herramienta | Salida |
|---|---|---|---|
| 1. Unir R1 y R2 | `merge` | vsearch | `results/manual/02_merge/` |
| 2. Recortar cebadores | `trim` | cutadapt | `results/manual/03_trim/` |
| 3. Filtrar por longitud y N | `filter_reads` | cutadapt | `results/manual/04_filter/` |
| 4. Colapsar y contar | `collapse` | seqkit y vsearch | `results/manual/05_count/` |
| 5. Tabla en formato largo | `counts_long` | pandas | `results/tables/counts_long.tsv` |
| 6. Comparar dos rondas | `compare_rounds` | pandas | `results/tables/enrichment_{a}_vs_{b}.tsv` |

> [!NOTE]
> El control de calidad inicial (FastQC y MultiQC) se hace aparte, antes del pipeline.

## Parámetros

Todos viven en `config/config.yaml`, y ninguna regla lleva valores escritos dentro.

```yaml
merge:
  min_overlap: 15
  max_diffs: 5
  allow_stagger: true
trim:
  fwd: CCGTGACTTAGGTCCAAG
  rc_rev: TTGCGCATAAGCCTAACC
  error_rate: 0.12
filter:
  min_len: 38
  max_len: 42
  max_n: 0
compare:
  round_a: 7
  round_b: 10
  min_count: 10
  pseudocount: 1
```

## Tablas de salida

| Tabla | Contenido |
|---|---|
| `counts_long.tsv` | Una fila por secuencia y librería, con las columnas `sequence`, `sample`, `round`, `count`, `total_reads` y `rpm` |
| `enrichment_{a}_vs_{b}.tsv` | Columnas `sequence`, `count_a`, `count_b`, `rpm_a`, `rpm_b`, `log2fc` y `absent_a` |

`enrichment_{a}_vs_{b}.tsv` incluye solo las secuencias con al menos `min_count` lecturas en alguna de las dos rondas y está ordenada por `log2fc`, con desempate por recuento y por secuencia para que el resultado sea idéntico en cada ejecución.

> [!NOTE]
> Las secuencias ausentes en la ronda `a` llevan `absent_a = True`, y su cociente es un mínimo y no un valor medido.

## Añadir rondas

1. Copiar los FASTQ nuevos a `data/raw/`.
2. Añadir sus líneas a `config/samples.tsv`.
3. Ejecutar de nuevo. La tabla en formato largo incorpora las rondas nuevas sin cambiar el código.

## Estructura

```text
.
├── config/      tabla de muestras y parámetros
├── workflow/    Snakefile, reglas (rules/) y scripts propios (scripts/)
├── data/raw/    FASTQ originales
├── results/     salidas de cada paso
└── logs/        registros de cada ejecución
```
