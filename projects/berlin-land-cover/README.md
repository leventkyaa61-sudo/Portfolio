# Berlin Land Cover Classification

## Remote Sensing and Machine Learning

### Project Overview

This research project investigates urban land cover
classification in Berlin, Germany, using Sentinel-2
satellite imagery and supervised machine learning.

### Key Results

| Parameter | Result |
|---|---:|
| Study area | 890.67 km2 |
| Satellite data | 3.8 GB |
| Pixel grid | 10 m |
| Classified pixels | 8,713,189 |
| Training samples | 15,000 |
| Testing samples | 7,500 |
| Random Forest agreement | 80.09% |
| SVM agreement | 81.81% |
| Orthophoto pilot agreement | 86.67% |
| Map agreement | 77.75% |

### Final Classification Map

![Classification Map](maps/berlin_final_comparison.png)

### Methodology

- Sentinel-2 data acquisition
- Coordinate transformation and mosaicking
- Cloud masking and radiometric analysis
- NDVI, NDWI and NDBI calculation
- Spatially separated sampling
- Random Forest classification
- Support Vector Machine classification
- Reference agreement assessment
- Orthophoto-based pilot validation

### Technologies

- Python
- NumPy
- Pandas
- Rasterio
- GeoPandas
- Scikit-learn
- Matplotlib
- PySTAC
- Microsoft Planetary Computer

### Data Sources

- Copernicus Sentinel-2
- ESA WorldCover 2021
- Geoportal Berlin
- Berlin DOP20RGBI 2021

### Scientific Limitations

WorldCover-based evaluation measures reference
agreement rather than independent ground truth accuracy.

The orthophoto pilot assessment included 30 interpretable
samples. Twenty ambiguous samples were excluded.

The workflow, code development and preliminary
orthophoto interpretation received AI assistance.

### Research Report

The full research report is available in the reports
directory.

### Research Areas

Earth Observation, Remote Sensing, GIS,
Geospatial Data Science and Machine Learning.

