<h1 align="center">HT-SELEX Analyzer</h1>
<p align="center"><b>Pipeline de análisis de HT-SELEX</b></p>

<p align="center">
  <img alt="Snakemake" src="https://img.shields.io/badge/snakemake-9.24-039475">
  <img alt="conda" src="https://img.shields.io/badge/entorno-conda-44A833">
  <img alt="Plataforma" src="https://img.shields.io/badge/plataforma-linux-lightgrey">
</p>

Pipeline reproducible para analizar datos de secuenciación masiva (NGS) de un SELEX de aptámeros con cualquier número de rondas. Parte de los FASTQ de cada ronda y llega a una tabla de recuentos normalizados, a comparaciones entre rondas y a las trayectorias de cada secuencia (cuáles ganan o pierden relevancia).

## Instalación

Requiere Linux y conda o mamba. Las versiones de las herramientas están fijadas en `environment.yml`.

```bash
mamba env create -f environment.yml
conda activate aptamers
```

## Uso

1. Copiar los FASTQ de cada librería a `data/`, con los nombres `{muestra}_R1_001.fastq.gz` y `{muestra}_R2_001.fastq.gz`.
2. Añadir una línea por librería a `config/samples.tsv`. El nombre debe coincidir con el prefijo de los archivos y cada ronda solo puede aparecer una vez:

   ```text
   sample          round
   TURBO_R1_S2     1
   TURBO_R2_S3     2
   ```

   Las columnas opcionales `fwd` y `rc_rev` permiten usar otros cebadores en una librería concreta. Si se dejan vacías, se usan los de `config.yaml`.

3. Ajustar los [parámetros](#parámetros) en `config/config.yaml`.
4. Ejecutar siempre desde la raíz del proyecto:

   ```bash
   snakemake -s workflow/Snakefile -n      # simulacro
   snakemake -s workflow/Snakefile -c4     # ejecución con 4 núcleos
   ```

Para añadir rondas, se repiten los pasos 1 y 2 y se vuelve a ejecutar. Todas las tablas y figuras las incorporan sin cambiar el código. Al arrancar se comprueba `samples.tsv`, y el pipeline se detiene con un mensaje claro si hay muestras o rondas repetidas o si se pide comparar una ronda que no existe.

## Pasos

```mermaid
flowchart LR
    A[FASTQ<br/>R1 y R2] --> B[merge<br/>vsearch]
    B --> C[trim<br/>cutadapt]
    C --> D[filter_reads<br/>cutadapt]
    D --> E[collapse<br/>vsearch]
    E --> F[counts_long<br/>pandas]
    E --> G[compare_rounds<br/>pandas]
    E --> H[trajectories<br/>pandas]
    E --> I[read_tracking<br/>pandas]
    H --> J[plot_trajectories<br/>matplotlib]
````

| Regla | Herramienta | Salida |
|---|---|---|
| `merge`: une R1 y R2 | vsearch | `results/manual/02_merge/` |
| `trim`: recorta cebadores | cutadapt | `results/manual/03_trim/` |
| `filter_reads`: filtra por longitud y N | cutadapt | `results/manual/04_filter/` |
| `collapse`: colapsa y cuenta | seqkit, vsearch | `results/manual/05_count/` |
| `counts_long`: recuentos y RPM de todas las rondas | pandas | `results/tables/counts_long.tsv` |
| `compare_rounds`: cambio entre parejas de rondas | pandas | `results/tables/enrichment_{a}_vs_{b}.tsv` |
| `trajectories`: trayectorias de todas las rondas | pandas, matplotlib | `results/tables/trajectories*.tsv`, `results/figures/` |
| `read_tracking`: lecturas que quedan tras cada paso | pandas | `results/tables/read_tracking.tsv` |

## Parámetros

```yaml
merge:   {min_overlap: 15, max_diffs: 5, allow_stagger: true}
trim:    {fwd: CCGTGACTTAGGTCCAAG, rc_rev: TTGCGCATAAGCCTAACC, error_rate: 0.12}
filter:  {min_len: 38, max_len: 42, max_n: 0}
compare:
  pairs:                # parejas de rondas; también vale la palabra consecutive
    - [0, 10]
    - [7, 10]
  min_count: 10         # recuento mínimo en alguna de las dos rondas
  pseudocount: 1
trajectory:
  min_count: 10         # se sigue toda secuencia que lo alcanza en alguna ronda
  pseudocount: 1
  min_rounds: 3         # rondas mínimas con la secuencia detectada
  trend_slope: 0.25     # pendiente mínima de log2(RPM) por ronda
  spearman_min: 0.5     # monotonía mínima (Spearman con la ronda)
  top_n: 20             # secuencias en las tablas y figuras de ganadoras y perdedoras
```

## Resultados

Cada tabla `enrichment` está ordenada por `log2fc`, con desempate por recuento y por secuencia para que el resultado sea idéntico en cada ejecución.

En `trajectories.tsv` cada secuencia recibe una categoría:

| Categoría | Criterio |
|---|---|
| `rising` / `falling` | Pendiente de log2(RPM) por ronda de al menos `trend_slope` (positiva o negativa) con tendencia monótona |
| `transient` | Máximo en una ronda intermedia, al menos el doble que en la primera y la última |
| `sporadic` | Detectada en menos de `min_rounds` rondas |
| `stable` | El resto |

`trajectory_gainers.tsv` y `trajectory_losers.tsv` recogen las secuencias que más ganan y pierden relevancia. Hay una sola librería por ronda y no hay réplicas, así que el análisis mide el ruido de muestreo pero no la variabilidad entre repeticiones del experimento.

## Estructura

```text
ht-selex-pipeline
├── config/      tabla de muestras y parámetros
├── workflow/    Snakefile, reglas (rules/) y scripts propios (scripts/)
├── data/        FASTQ originales
├── results/     salidas de cada paso
└── logs/        registros de cada ejecución
```