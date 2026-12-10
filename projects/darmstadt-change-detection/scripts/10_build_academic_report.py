from pathlib import Path
import csv, html, re, sys
try:
    import markdown
except ImportError:
    sys.exit('Install markdown first: python -m pip install markdown')

root = Path.cwd()
required = ['results/common_pixel_statistics.csv','results/change_statistics.csv','results/sensitivity_analysis.csv','results/selected_scenes.csv','maps/darmstadt_boundary.png','maps/darmstadt_comparison.png','maps/annual_index_trends.png','maps/darmstadt_change_detection.png','maps/sensitivity_analysis.png']
missing = [p for p in required if not (root/p).is_file()]
if missing:
    sys.exit('Run from the Darmstadt project folder. Missing: '+', '.join(missing))
def read(name):
    with (root/'results'/name).open(newline='') as f:
        return list(csv.DictReader(f))
def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def f(v,n=4): return f'{float(v):.{n}f}'
annual=read('common_pixel_statistics.csv'); change=read('change_statistics.csv'); sensitivity=read('sensitivity_analysis.csv'); scenes=read('selected_scenes.csv')
A={(r['index'],int(r['year'])):r for r in annual}; C={(r['index'],r['period']):r for r in change}
area=float(change[0]['common_area_km2']); pixels=round(area/0.0004)
coverage=area/121.98*100
for r in change:
    assert abs(sum(float(r[k]) for k in ['decrease_km2','stable_km2','increase_km2'])-area)<0.001, 'Area balance failed'
for r in sensitivity:
    assert abs(sum(float(r[k]) for k in ['decrease_pct','stable_pct','increase_pct'])-100)<0.01, 'Percentage balance failed'
for (idx,period),r in C.items():
    start,end=map(int,period.split('-'))
    assert abs(float(A[idx,end]['mean'])-float(A[idx,start]['mean'])-float(r['mean_change']))<0.00001, 'Mean consistency check failed'
scene_table=table(['Date','STAC item identifier','Coverage (%)','Retained SCL (%)'],[[r['date'],r['scene_id'],f(r['coverage_pct'],1),f(r['valid_pct'],3)] for r in scenes])
annual_table=table(['Index','Year','Mean','Median','SD','P05','P95'],[[r['index'],r['year']]+[f(r[k]) for k in ['mean','median','std','p05','p95']] for r in annual])
change_table=table(['Index','Period','Mean Δ','Decrease (km²)','Within (km²)','Increase (km²)'],[[r['index'],r['period'],f(r['mean_change']),f(r['decrease_km2'],3),f(r['stable_km2'],3),f(r['increase_km2'],3)] for r in change])
sens_table=table(['Index','Threshold','Decrease (%)','Within (%)','Increase (%)'],[[r['index'],f(r['threshold'],2)]+[f(r[k],2) for k in ['decrease_pct','stable_pct','increase_pct']] for r in sensitivity])
nd=C['NDVI','2019-2025']; nb=C['NDBI','2019-2025']
report=f'''# Multi-temporal assessment of vegetation and built-up spectral characteristics in Darmstadt, Germany

## A reproducible Sentinel-2 analysis of three June observations (2019–2025)

**Levent Kaya** · Independent academic portfolio research · Geomatics / Earth Observation

---

## Abstract

Reliable satellite-based monitoring of urban environments requires separating observed spectral differences from evidence of actual land-cover conversion. This study investigates changes in the Normalized Difference Vegetation Index (NDVI) and Normalized Difference Built-up Index (NDBI) in Darmstadt using three Sentinel-2 Level-2A observations acquired in June 2019, 2023 and 2025. A Python workflow integrates STAC catalogue search, municipal boundary extraction, scene classification masking, radiometric quality control, spatial alignment and pixel-wise differencing. All observations are compared on a common 20 m grid comprising {pixels:,} valid pixels ({area:.3f} km²). Mean NDVI changed from {f(A['NDVI',2019]['mean'])} to {f(A['NDVI',2025]['mean'])}, and mean NDBI from {f(A['NDBI',2019]['mean'])} to {f(A['NDBI',2025]['mean'])}. At an exploratory threshold of ±0.10, NDVI increased beyond the threshold over {f(nd['increase_pct'],2)}% of the common area and decreased over {f(nd['decrease_pct'],2)}%; the corresponding NDBI proportions were {f(nb['increase_pct'],2)}% and {f(nb['decrease_pct'],2)}%. Sensitivity analysis demonstrates that the estimated change extent depends strongly on threshold selection. The results establish a reproducible baseline for exploratory urban environmental monitoring, but do not independently establish permanent vegetation gain or urban expansion.

**Keywords:** Sentinel-2; NDVI; NDBI; Earth observation; spectral change detection; radiometric quality control; STAC; urban environment.

## 1. Introduction

Urban landscapes consist of heterogeneous mixtures of vegetation, impervious surfaces, exposed soil and water. Their spectral properties can vary as a result of both land-cover transitions and transient environmental processes. Consequently, comparing satellite images across years requires consistent spatial sampling, radiometric interpretation and explicit acknowledgement of uncertainty.

Normalized red and near-infrared combinations are established indicators of photosynthetically active vegetation (Tucker, 1979). The NDBI approach introduced by Zha et al. (2003) exploits contrast between shortwave infrared and near-infrared reflectance to highlight built-up spectral characteristics. In the present study, NDBI is retained as a continuous index rather than a binary urban classification. Neither index is interpreted as a direct measurement of land-cover area.

The purpose is to assess the direction, spatial distribution and threshold sensitivity of spectral changes using a transparent, reproducible workflow. The research addresses three questions:

1. How do the spatial mean and distribution of NDVI and NDBI differ between the three observation dates?
2. Where and over what extent do pixel-level spectral changes exceed a specified threshold?
3. How sensitive are estimated change areas to the threshold, and what limits their interpretation?

The contribution is an applied geomatics workflow, not the introduction of a new spectral index or a validated urban growth model.

## 2. Study area

Darmstadt is a municipality in Hessen, Germany, with a heterogeneous urban, agricultural and forested landscape. The municipal boundary was retrieved from OpenStreetMap using Nominatim and projected from WGS 84 to WGS 84 / UTM zone 32N (EPSG:32632). The computed planar polygon area was 121.98 km², compared with the published municipal area of 122.07 km² (Statistikportal, n.d.), a difference of approximately 0.074%. This agreement is a basic plausibility check rather than independent verification of every boundary segment. A single boundary is used for all dates to maintain a consistent spatial domain; historical administrative boundary changes were not assessed.

![Municipal boundary](../maps/darmstadt_boundary.png)

*Figure 1. Study area in UTM zone 32N. Boundary data: © OpenStreetMap contributors.*

## 3. Data and methods

### 3.1 Scene selection and temporal sampling

Sentinel-2 Level-2A provides atmospherically corrected surface reflectance and scene classification information (Copernicus, n.d.). The Earth Search STAC API (`sentinel-2-l2a`) was queried for 1 June–31 August in 2019, 2023 and 2025 using the initial WGS 84 bounding box [8.55, 49.80, 8.77, 49.96] and catalogue cloud cover below 10%. Eighteen catalogue items were returned (10, 3 and 5 respectively); items need not represent distinct acquisition dates. Eight June items were then evaluated over the municipal polygon. The highest retained-pixel proportion within each year's June candidates was used to choose one scene. June was chosen to reduce seasonal differences, although it does not eliminate phenological or weather-related variation. Scene selection was not based on the resulting NDVI or NDBI change values.

**Table 1. Selected scenes and local quality-control results.**

{scene_table}

Coverage denotes the fraction of city pixels with nonzero SCL values. Retained SCL denotes the fraction belonging to classes 4, 5 or 6, not a validated classification accuracy.

### 3.2 Spectral inputs and spatial harmonization

**Table 2. Sentinel-2 inputs and processing configuration.**

| Band | Spectral region | Native resolution | Application |
|---|---|---:|---|
| B02 | Blue | 10 m | RGB |
| B03 | Green | 10 m | RGB |
| B04 | Red | 10 m | RGB, NDVI |
| B08 | Near infrared | 10 m | NDVI, NDBI |
| B11 | Shortwave infrared | 20 m | NDBI |
| SCL | Scene classification | 20 m | Quality masking |

The destination grid was defined from the projected municipal bounding box, with its upper-left origin aligned to multiples of 20 m. Reflectance bands were read onto this grid using average resampling, while SCL was resampled with nearest-neighbour interpolation to preserve categorical labels. A 20 m grid was selected to match B11 and avoid suggesting 10 m spatial detail for NDBI. Each grid cell represents 400 m² (0.0004 km²). The same CRS, transform and raster dimensions were used across dates and checked before differencing.

### 3.3 Quality masking and common observation domain

Only SCL classes 4 (vegetation), 5 (non-vegetated surfaces) and 6 (water) were retained. Other classes, including clouds, cloud shadow and unclassified pixels, were excluded. Pixels outside the municipal boundary were masked; zero-valued source reflectance samples were treated as NoData by the processing code. The final observation mask M is the intersection of finite pixels across all six index rasters:

<div class="equation">M = ⋂<sub>t ∈ {{2019, 2023, 2025}}</sub> [finite(NDVI<sub>t</sub>) ∩ finite(NDBI<sub>t</sub>)]</div>

The resulting common domain contains {pixels:,} pixels ({area:.3f} km²), approximately {coverage:.2f}% of the computed polygon area. The difference reflects masking and raster discretization. This intersection prevents unequal observation footprints from driving the reported differences, but does not guarantee that excluded locations are representative of the city.

### 3.4 Radiometric quality control

Surface reflectance was reconstructed from stored digital values (DN) using a scale and applicable additive offset:

<div class="equation">ρ = DN × s + o</div>

An initial processing pass used scale s = 0.0001 and offset o = −0.1 as listed in the asset metadata. Diagnostic summaries revealed that 92.49–94.33% of blue-band pixels were negative. The three STAC items reported `earthsearch:boa_offset_applied = true`, with processing baselines 05.00, 05.09 and 05.11. Earth Search documentation and reported metadata inconsistencies explain why duplicate offset application must be considered (Element 84, n.d.; issue #71).

The workflow was revised to use effective offset zero for these flagged COG assets. Reprocessing removed the observed negative values and retained the original valid pixel counts.

**Table 3. Blue-band negative reflectance diagnostic.**

| Year | Initial negative (%) | Revised negative (%) | Valid multispectral pixels |
|---|---:|---:|---:|
| 2019 | 94.33 | 0.00 | 304,501 |
| 2023 | 92.49 | 0.00 | 304,718 |
| 2025 | 94.24 | 0.00 | 303,509 |

The correction is supported by metadata and distribution diagnostics for these scenes. Absence of negative values is not itself proof of absolute radiometric accuracy; legitimate negative surface reflectance estimates may occur. No independent comparison with original JP2 products or another provider was conducted, and the metadata flag may be unreliable for other scenes. The rule should therefore be reassessed for new acquisitions.

### 3.5 Spectral indices

Using surface reflectance ρ, the indices were calculated as:

<div class="equation">NDVI = (ρ<sub>B08</sub> − ρ<sub>B04</sub>) / (ρ<sub>B08</sub> + ρ<sub>B04</sub>)</div>

<div class="equation">NDBI = (ρ<sub>B11</sub> − ρ<sub>B08</sub>) / (ρ<sub>B11</sub> + ρ<sub>B08</sub>)</div>

Pixels with denominator magnitude ≤ 10⁻⁶ were excluded. The indices are dimensionless. Higher NDVI commonly indicates stronger vegetation-related spectral response, while higher NDBI can indicate built-up or exposed surfaces relative to vegetation (Tucker, 1979; Zha et al., 2003). NDBI is also affected by surface moisture and soil properties.

### 3.6 Pixel-based differencing and sensitivity analysis

For index I, the change at a common valid pixel p was defined as:

<div class="equation">ΔI(p) = I<sub>later</sub>(p) − I<sub>earlier</sub>(p)</div>

Three intervals were analysed: 2019–2023, 2023–2025 and 2019–2025. For threshold τ, pixels were classified as decrease (ΔI &lt; −τ), within threshold (|ΔI| ≤ τ) or increase (ΔI &gt; τ). The principal threshold was τ = 0.10, with 0.05 and 0.15 used for sensitivity testing. These values were exploratory choices, not calibrated detection limits. Class area equals pixel count multiplied by 0.0004 km²; percentages use the common valid pixel count as denominator.

Descriptive statistics include mean, median, spatial standard deviation and the 5th and 95th percentiles. No significance tests are reported: spatial autocorrelation and the limited number of observation dates make treating individual pixels as independent temporal replicates inappropriate.

## 4. Results

### 4.1 Spatial and temporal characteristics

![RGB and spectral index maps](../maps/darmstadt_comparison.png)

*Figure 2. RGB, NDVI and NDBI for the three June observations. NDVI uses a brown–cream–teal palette; NDBI uses a blue–white–red palette. Both index scales are fixed at −1 to +1 across dates. White gaps may represent masked observations.*

Visual inspection indicates high NDVI across much of the eastern forested landscape and lower values in the central urban fabric. More heterogeneous differences appear in the northern and southwestern agricultural areas. These spatial observations are qualitative and have not been verified against independent reference polygons.

**Table 4. Descriptive spectral statistics on the common observation domain.**

{annual_table}

![Mean spectral index observations](../maps/annual_index_trends.png)

*Figure 3. Spatial means at the three acquisition dates. Connecting lines are a visual aid and do not imply continuous measurements or annual trends.*

Mean NDVI decreased slightly between 2019 and 2023 (Δ = {f(C['NDVI','2019-2023']['mean_change'])}) and subsequently increased (Δ = {f(C['NDVI','2023-2025']['mean_change'])}). Mean NDBI decreased in the first interval (Δ = {f(C['NDBI','2019-2023']['mean_change'])}) and increased in the second (Δ = {f(C['NDBI','2023-2025']['mean_change'])}). The net changes of {f(nd['mean_change'])} and {f(nb['mean_change'])}, respectively, show that the intermediate observation differs from a simple monotonic trajectory. The within-date standard deviations describe spatial heterogeneity, not measurement uncertainty or confidence intervals.

### 4.2 Spatial change areas

![Spectral change maps](../maps/darmstadt_change_detection.png)

*Figure 4. Pixel-wise index differences for all three periods, displayed on a consistent −0.5 to +0.5 colour scale (values beyond the limits are saturated). The analysis itself uses unclipped differences. Brown/blue indicate negative changes and teal/red positive changes for NDVI/NDBI respectively; masked cells may appear white.*

**Table 5. Mean spectral differences and change-class areas, τ = 0.10.**

{change_table}

For 2019–2025, NDVI increases beyond 0.10 occupied {f(nd['increase_km2'],3)} km², compared with {f(nd['decrease_km2'],3)} km² of decreases. NDBI decreases occupied {f(nb['decrease_km2'],3)} km², compared with {f(nb['increase_km2'],3)} km² of increases. The majority of the common observation area remained within the selected threshold for both indices ({f(nd['stable_pct'],2)}% and {f(nb['stable_pct'],2)}%, respectively). These areas quantify index responses and are not estimates of newly vegetated or newly built-up land.

### 4.3 Threshold sensitivity

![Sensitivity analysis](../maps/sensitivity_analysis.png)

*Figure 5. Change-class proportions for 2019–2025 at three thresholds. The denominator is identical for all bars.*

**Table 6. Sensitivity of change categories to threshold selection (% of common area).**

{sens_table}

As the threshold increases, the share within the threshold necessarily grows because the classification interval widens. More informative is the magnitude of this effect: the NDVI within-threshold share rises from {f(sensitivity[0]['stable_pct'],2)}% to {f(sensitivity[2]['stable_pct'],2)}% for the tested thresholds (ordered as 0.05, 0.10, 0.15), demonstrating that reported change extent is conditional on the definition of change. The direction of the increase/decrease imbalance persists across the tested thresholds for both indices, but that consistency is not independent validation of a land-cover transition.

## 5. Discussion

### 5.1 Interpretation and alternative explanations

The positive net mean NDVI and negative net mean NDBI suggest stronger vegetation-related spectral response and weaker built-up-related spectral contrast on the selected 2025 observation relative to 2019. This relationship is plausible because both indices contain NIR reflectance, with opposing signs in their numerators. They are not independent corroborating measures. Neither the mean nor the change area establishes a causal relationship with urban policy or actual construction activity.

Local changes in crop development, forest canopy condition, soil moisture and illumination could account for part of the mapped differences. The 16-day span between the earliest and latest calendar acquisition dates (13–29 June) is particularly relevant for agricultural phenology. The observations do not provide evidence about intervening years, intra-seasonal variation or long-term persistence.

### 5.2 Strengths and limitations

The workflow's strengths are explicit scene identifiers, a fixed spatial grid, conservative SCL masking, a common observation footprint, a documented radiometric diagnostic and transparent threshold testing. The study area is largely retained after masking. These checks improve internal comparability without establishing external accuracy.

| Limitation | Consequence | Proposed next step |
|---|---|---|
| Three single-date images | Seasonal and interannual effects cannot be separated reliably | Multi-scene June composites and more years |
| Uncalibrated thresholds | Change area depends on a chosen rule | Calibrate using stable and changed reference samples |
| No independent reference labels | No land-cover accuracy or conversion estimates | Compare with orthophotos or dated reference maps |
| Residual radiometric and registration uncertainty | Spectral or edge differences may be artefacts | Compare JP2 and COG values; inspect stable targets and co-registration |
| 20 m mixed pixels | Small features and heterogeneous urban surfaces are unresolved | Validate with higher-resolution reference imagery |
| NoData treatment and masks | Selection bias or loss of very dark samples may occur | Audit masks and compare alternative masking policies |

The analysis should therefore be interpreted as descriptive and exploratory rather than predictive, inferential or causal. No confusion matrix, classification accuracy, field validation or statistical significance is claimed.

## 6. Conclusion

A reproducible Python workflow was applied to three Sentinel-2 observations of Darmstadt. After radiometric quality control and common-grid masking, {pixels:,} pixels were available for consistent comparisons. Mean NDVI increased by {f(nd['mean_change'])} and mean NDBI decreased by {abs(float(nb['mean_change'])):.4f} between the selected 2019 and 2025 observations. At the principal threshold, most pixels were within ±0.10; the sensitivity analysis showed that estimated change extents depend substantially on the threshold. The study provides a technically transparent baseline for future validated analyses of urban and vegetation dynamics, while avoiding unsupported claims of permanent land-cover conversion.

## 7. Reproducibility and research transparency

The workflow was executed with Python 3.13.2 and NumPy, pandas, Rasterio, GeoPandas, Matplotlib, PySTAC Client and Shapely. The input catalogue, selected scene IDs, original STAC metadata, municipal boundary, processing scripts, index rasters and CSV summaries provide an audit trail. The following sequence reproduces the core processing steps from the project root:

| Script | Purpose |
|---|---|
| 01_search_sentinel.py | Catalogue query and candidate selection |
| 02_boundary.py | Municipal polygon and study area map |
| 03_quality_control.py | Local SCL coverage and quality |
| 04_prepare_bands.py | Spatial alignment and corrected reflectance |
| 05_radiometric_check.py | Reflectance diagnostics |
| 06_generate_maps.py | RGB and index products |
| 07_change_detection.py | Pixel differences and change area |
| 09_statistical_analysis.py | Common pixel summaries and sensitivity |
| 10_build_academic_report.py | Report generation and CSV consistency checks |

The report generator checks that change-class areas sum to the common area, sensitivity percentages sum to 100%, and mean differences match the corresponding annual means. These are arithmetic consistency checks rather than independent scientific validation. Live catalogue queries and boundary retrieval can change over time; archived metadata and selected item identifiers should be retained. A pinned package list should accompany the published project. The study uses open satellite and boundary data; relevant provider attribution and licensing requirements apply. AI assistance was used in code development, troubleshooting and report drafting; the workflow was executed by the author, who should review and verify the final report before submission.

## References

- Copernicus. (n.d.). *Sentinel-2 data documentation*. [Copernicus Data Space Ecosystem](https://documentation.dataspace.copernicus.eu/Data/Sentinel2.html).
- Element 84. (n.d.). *Earth Search: Sentinel-2 L2A collection documentation*. [Technical documentation](https://github.com/Element84/earth-search/blob/main/docs/collections/sentinel-2-l2a.md).
- Element 84. (n.d.). *Sentinel-2 L2A offset anomalies*, issue #71. [Issue tracker](https://github.com/Element84/earth-search/issues/71). Technical issue report, not peer-reviewed literature.
- OpenStreetMap contributors. (n.d.). *Copyright and license*. [OpenStreetMap](https://www.openstreetmap.org/copyright).
- Statistikportal. (n.d.). *Gemeindeverzeichnis: Darmstadt, 06411000*. [Municipal statistics](https://www.statistikportal.de/de/gemeindeverzeichnis/06411000).
- Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment, 8*(2), 127–150. [doi:10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257(79)90013-0).
- Zha, Y., Gao, J., & Ni, S. (2003). Use of normalized difference built-up index in automatically mapping urban areas from TM imagery. *International Journal of Remote Sensing, 24*(3), 583–594. [doi:10.1080/01431160304987](https://doi.org/10.1080/01431160304987).
'''
# Use lookup rather than relying on row order for the sensitivity narrative.
S={(r['index'],round(float(r['threshold']),2)):r for r in sensitivity}
report=report.replace(f"{f(sensitivity[0]['stable_pct'],2)}% to {f(sensitivity[2]['stable_pct'],2)}% for the tested thresholds (ordered as 0.05, 0.10, 0.15)",f"{f(S['NDVI',0.05]['stable_pct'],2)}% to {f(S['NDVI',0.15]['stable_pct'],2)}% across the tested thresholds")
# Backup the earlier report only once.
(root/'reports').mkdir(exist_ok=True)
for ext in ['md','html']:
    old=root/'reports'/f'research_report.{ext}'; backup=root/'reports'/f'research_report_previous.{ext}'
    if old.exists() and not backup.exists(): backup.write_bytes(old.read_bytes())
(root/'reports/research_report.md').write_text(report,encoding='utf-8')
body=markdown.markdown(report,extensions=['tables','fenced_code'])
# Build an accessible contents list and wrap tables for narrow screens.
nav=[]
def anchor(m):
    label=m.group(1); key='section-'+str(len(nav)+1); nav.append((key,label)); return f'<h2 id="{key}">{label}</h2>'
body=re.sub(r'<h2>(.*?)</h2>',anchor,body)
body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
contents=''.join(f'<a href="#{key}">{label}</a>' for key,label in nav[1:])
css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f0f3f5;color:#24333c;font:16px/1.7 Georgia,serif}main{max-width:1040px;margin:36px auto;background:white;padding:58px 68px;border:1px solid #dbe2e6}header{font:600 12px/1.5 Arial,sans-serif;letter-spacing:.16em;color:#17675e;border-top:5px solid #17675e;padding-top:18px;margin-bottom:28px}h1,h2,h3,th,nav{font-family:Arial,sans-serif}h1{font-size:36px;line-height:1.18;letter-spacing:-.025em;color:#132e3b;margin:0 0 16px}h2{font-size:23px;line-height:1.3;color:#183b49;margin:42px 0 14px;border-bottom:1px solid #cbd8dd;padding-bottom:9px;scroll-margin-top:20px}h1+h2{font-size:19px;font-weight:400;border:0;margin:0 0 20px;color:#53666f}h3{font-size:17px;color:#17675e;margin-top:28px}p{margin:12px 0}a{color:#17675e;overflow-wrap:anywhere}hr{border:0;border-top:1px solid #dbe2e6}nav{padding:18px 22px;background:#f3f7f7;border-left:3px solid #17675e;margin:24px 0;display:grid;grid-template-columns:1fr 1fr;gap:7px 20px;font-size:13px}nav strong{grid-column:1/-1;color:#183b49}nav a{text-decoration:none}img{display:block;width:auto;max-width:100%;max-height:760px;margin:24px auto 10px}p:has(>img)+p{font:13px/1.5 Arial,sans-serif;color:#53666f;margin-bottom:24px}table{width:100%;border-collapse:collapse;font:13px/1.45 Arial,sans-serif;font-variant-numeric:tabular-nums;margin:12px 0 22px}th{background:#183b49;color:white;text-align:left;font-weight:600}th,td{padding:10px 9px;border-bottom:1px solid #dce4e8;vertical-align:top}tr:nth-child(even){background:#f3f7f7}.table-wrap{overflow-x:auto}.equation{padding:13px 10px;margin:14px 0;background:#f3f7f7;text-align:center;font-size:17px;overflow-wrap:anywhere}code{font: .85em ui-monospace,monospace;overflow-wrap:anywhere}footer{border-top:1px solid #dce4e8;margin-top:40px;padding-top:12px;color:#647780;font:12px Arial,sans-serif}@media(max-width:700px){main{padding:26px 18px;margin:0;border:0}h1{font-size:28px}nav{grid-template-columns:1fr}table{min-width:440px}}@media print{body{background:white}main{border:0;margin:0;padding:0;max-width:none}nav{display:none}h2,h3{break-after:avoid}img,table,.equation{break-inside:avoid}img{max-height:180mm}th{background:#183b49!important;color:white!important;print-color-adjust:exact}a{color:inherit} @page{size:A4;margin:18mm}}'''
html_doc='<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Darmstadt | Research report</title><style>'+css+'</style></head><body><main><header>GEOMATICS &amp; EARTH OBSERVATION &nbsp; / &nbsp; RESEARCH PORTFOLIO 05</header>'+body.replace('<hr />','<hr /><nav aria-label="Contents"><strong>CONTENTS</strong>'+contents+'</nav>',1)+'<footer>Levent Kaya · Independent research portfolio</footer></main></body></html>'
(root/'reports/research_report.html').write_text(html_doc,encoding='utf-8')
print('Research report generated: reports/research_report.md and .html')
print('CSV consistency checks passed. Previous reports backed up if present.')
