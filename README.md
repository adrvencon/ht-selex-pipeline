# Aptámeros TURBO

Pipeline de análisis bioinformático de datos de secuenciación de nueva generación (NGS) procedentes de un experimento de **SELEX de aptámeros frente a microbiota de pacientes controladores y progresores del VIH**.

El objetivo es procesar y analizar los datos de secuenciación de las distintas rondas de SELEX para estudiar la abundancia y el enriquecimiento de las secuencias, identificar secuencias relacionadas y explorar posibles motivos y familias de aptámeros.

## Requisitos

Las dependencias del entorno se encuentran definidas en `environment.yml`.

## Instalación del entorno

Clonar el repositorio y acceder al directorio del proyecto:

```bash
git clone https://github.com/adrvencon/aptamers-turbo.git
cd aptamers-turbo
```

Crear el entorno a partir del archivo de configuración:

```bash
mamba env create -f environment.yml
```

Activar el entorno:

```bash
conda activate aptamers
```

## Ejecución

El pipeline se ejecuta mediante Snakemake, que gestiona las dependencias entre reglas y el orden de ejecución de los distintos pasos del análisis.

### Ejecución por defecto

```bash
snakemake -s workflow/Snakefile --cores 4
```

El número de núcleos puede ajustarse según los recursos disponibles.

## Estructura del repositorio

```text
aptamers-turbo
├── workflow/
│   └── rules/       # Reglas que definen los pasos del pipeline
├── logs/            # Registros de ejecución y mensajes de los procesos
├── results/         # Resultados generados en las distintas etapas
├── docs/            # Documentación y archivos de referencia
├── environment.yml  # Definición del entorno y sus dependencias
└── README.md        # Documentación del proyecto
```