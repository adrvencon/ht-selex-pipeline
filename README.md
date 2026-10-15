# Aptámeros TURBO

Análisis de datos de NGS de un SELEX de aptámeros frente a microbiota de pacientes controladores y progresores de HIV.

## Entorno

    mamba env create -f environment.yml
    conda activate aptamers

## Estructura

- config/: tabla de muestras y cebadores
- data/raw/: FASTQ originales
- scripts/: un script por paso del análisis
- results/: salidas de cada paso
- docs/: memoria y cuaderno de notas
