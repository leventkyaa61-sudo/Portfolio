[README.md](https://github.com/user-attachments/files/36177859/README.md)
# Darmstadt Multi-Temporal Change Detection

**Author:** Levent Kaya

## Research Overview

Sentinel-2 based analysis of vegetation and built-up
spectral characteristics in Darmstadt, Germany.

- Observation years: 2019, 2023, 2025
- Spatial resolution: 20 m
- Common valid pixels: 303,210
- Common study area: 121.284 km2
- CRS: EPSG:32632
- Programming language: Python 3.13.2

## Key Findings

- Mean NDVI change: +0.0250
- Mean NDBI change: -0.0178
- Sensitivity thresholds: 0.05, 0.10, 0.15

## Research Report

[Full academic report](reports/research_report.html)

## Repository Contents

- data: Processed raster data and metadata
- maps: Maps and statistical visualizations
- scripts: Python processing scripts
- results: Numerical analysis outputs
- reports: Academic research report
- analysis_files.zip: Scripts, CSV results and metadata

## Reproducibility

Install the dependencies in requirements.txt.
Run the numbered processing scripts from the
project root. Script 08 is an optional map layout.
The saved boundary and metadata preserve the
inputs used in the analysis.

## Data Sources

- Copernicus Sentinel-2 Level-2A
- Element 84 Earth Search
- OpenStreetMap contributors

## Limitations

Spectral index changes do not independently
confirm permanent land-cover conversion.
