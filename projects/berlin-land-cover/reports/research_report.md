# Machine Learning-Based Land Cover Classification Using Sentinel-2 Imagery

## A Comparative Study of Random Forest and Support Vector Machine in Berlin, Germany

## Abstract

This study investigates supervised machine learning for urban land cover classification in Berlin, Germany, using Sentinel-2 Level-2A imagery acquired on 17 June 2021. Five spectral bands and three spectral indices were used to train Random Forest and Support Vector Machine classifiers.

A spatially separated sampling strategy generated 15,000 training samples and 7,500 test samples using ESA WorldCover 2021 labels. Random Forest and SVM achieved reference agreement rates of 80.09% and 81.81%, respectively. An exploratory assessment using aerial orthophotos yielded 86.67% agreement for both models across 30 interpretable samples.

The results demonstrate the potential and limitations of single-date satellite imagery for urban land cover mapping.

## 1. Introduction

Urban land cover classification supports environmental monitoring, spatial planning and sustainable urban development. Satellite remote sensing and machine learning provide methods for mapping heterogeneous urban environments.

This study compares Random Forest and SVM classifiers and investigates their ability to distinguish five major land cover classes.

## 2. Study Area and Data

Berlin, Germany, was selected as the study area, covering approximately 890.67 square kilometres.

The datasets included:

- Five Sentinel-2B Level-2A scenes
- ESA WorldCover 2021 v200
- Official Berlin administrative boundaries
- Berlin DOP20RGBI 2021 orthophotos

Approximately 3.8 GB of satellite data were collected.

## 3. Methodology

### 3.1 Image Preprocessing

Satellite scenes were reprojected to WGS 84 / UTM Zone 33N (EPSG:32633), mosaicked and clipped to the administrative boundary.

Scene Classification Layer values 4, 5 and 6 were retained. Valid pixels represented 97.83% of the study area.

A common 10 m grid was used. The original 20 m SWIR band was resampled using nearest-neighbour interpolation.

![Sentinel-2 RGB composite](../maps/berlin_rgb.png)

### 3.2 Spectral Feature Extraction

Eight input features were used:

Blue, Green, Red, NIR, SWIR, NDVI, NDWI and NDBI.

Reflectance values were calculated using a quantification factor of 10,000. Product metadata indicated processing baseline 03.00.

![NDVI](../maps/berlin_ndvi.png)
![NDWI](../maps/berlin_ndwi.png)
![NDBI](../maps/berlin_ndbi.png)

### 3.3 Spatial Sampling

The study area was divided into 2 km spatial blocks.

Training and testing blocks were separated, with 100 m exclusion buffers along block boundaries.

Five classes were retained:

- Tree cover
- Grassland
- Cropland
- Built-up
- Water

Each class contributed 3,000 training and 1,500 testing samples. No training and testing blocks overlapped.

### 3.4 Machine Learning

Random Forest was configured with 300 decision trees, square-root feature selection and a minimum leaf size of two.

SVM used an RBF kernel, C=10 and standardized input features.

Both classifiers were evaluated using the same spatially separated test dataset.

## 4. Results

| Metric | Random Forest | SVM |
|---|---:|---:|
| Reference agreement | 80.09% | 81.81% |
| Cohen's Kappa | 0.7512 | 0.7727 |
| Macro F1 | 0.8017 | 0.8187 |

![Random Forest confusion matrix](../maps/rf_confusion_matrix.png)
![SVM confusion matrix](../maps/svm_confusion_matrix.png)
![Random Forest feature importance](../maps/rf_feature_importance.png)

SWIR showed the highest impurity-based feature importance in the Random Forest model.

SVM was selected for full-area classification based on the observed test results.

A total of 8,713,189 valid pixels were classified.

![Final classification comparison](../maps/berlin_final_comparison.png)

Across 8,698,011 comparable pixels, SVM and WorldCover exhibited 77.75% map agreement.

![Land cover area comparison](../maps/landcover_comparison.png)

## 5. Orthophoto-Based Pilot Assessment

Fifty additional locations were randomly selected from testing blocks, excluding the original test sample locations.

High-resolution orthophotos were interpreted with AI assistance without consulting model predictions.

Twenty ambiguous samples were excluded. Both classifiers agreed with the proposed labels for 26 of the remaining 30 samples.

Pilot agreement: 86.67%.
Cohen's Kappa: 0.7861.

These results are exploratory and do not constitute a comprehensive independent accuracy assessment.

## 6. Discussion

SVM achieved slightly higher agreement with WorldCover than Random Forest.

The classification underestimated tree cover and overestimated grassland and cropland relative to WorldCover.

Possible explanations include class-balanced sampling, spectral similarities, mixed urban pixels and the use of single-date imagery.

The main limitations are:

- Dependence on WorldCover-derived training labels.
- Single-date Sentinel-2 imagery.
- Lack of hyperparameter optimization.
- Resampling of the original 20 m SWIR band.
- Exclusion of bare ground and wetland classes.
- Limited orthophoto sample size.
- Seasonal differences between satellite and aerial imagery.
- AI-assisted reference interpretation without independent expert verification.

Balanced test agreement should not be interpreted as area-weighted citywide accuracy. Model selection and evaluation used the same held-out test dataset.

Future research could investigate multi-temporal imagery, additional spectral bands, spatial cross-validation and expert-verified reference samples.

## 7. Conclusion

The study demonstrates a reproducible Python-based workflow integrating satellite data acquisition, geospatial preprocessing, spectral analysis, supervised machine learning and exploratory validation.

SVM achieved higher reference agreement in the initial experiment. However, substantial class-specific area differences highlight the need for improved temporal information and independent reference data.

## 8. AI Assistance and Reproducibility

ChatGPT assisted with workflow development, Python code generation, troubleshooting, interpretation of results, preliminary orthophoto labeling and report drafting.

The workflow was executed locally using real satellite and geospatial datasets. Python scripts, numerical outputs and generated maps document the computational process.

## 9. References

1. Copernicus. Sentinel-2 Products.
   https://sentiwiki.copernicus.eu/web/s2-products

2. Zanaga et al. (2022). ESA WorldCover 10 m 2021 v200.
   https://doi.org/10.5281/zenodo.7254221

3. Roberts et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography.
   https://doi.org/10.1111/ecog.02881

4. Geoportal Berlin. Digital Orthophotos 2021 (DOP20RGBI).
   https://gdi.berlin.de/services/wms/dop_2021

5. Microsoft Planetary Computer.
   https://planetarycomputer.microsoft.com/

