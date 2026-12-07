# Spatial Data Engineering and Population Analysis of Trabzon
Completed AI-assisted demonstration, December 2026. Data year: 2025.

Run `python -m pip install -r requirements.txt`, then `python analysis.py` from this directory. The script validates the two snapshots, joins by standardized district name, verifies the population total, computes WGS84 ellipsoidal geodesic distances, builds SQLite with an R-tree index, executes SQL queries and exports CSV, GeoJSON and charts.

Sources (accessed 7 December 2026):
- Turkey Administrative Divisions Dataset, Open Admin Data, CC BY 4.0, https://github.com/open-admin-data/turkey-administrative-divisions/blob/master/data/all-flat.csv (Trabzon district subset; names standardized, coordinates unchanged). https://creativecommons.org/licenses/by/4.0/
- TÜİK ADNKS 2025 district counts as reproduced by TurkiyeMap, https://turkiyemap.org/il/trabzon ; manually transcribed numeric facts.

Limitations: point locations are dataset representative points, not necessarily district seats or verified geometric centroids. Distance is not road distance or population-weighted accessibility. Population is aggregated by district, not located at each point. PostGIS was not available; SQLite/R-tree was actually executed. Input acquisition was manual; processing is automated. This is an open-data demonstration, not historical coursework. The initial pipeline and guided analysis code were prepared with AI assistance. The portfolio owner reproduced the pipeline locally, added the guided correlation and sensitivity code, executed it, and supplied the resulting plot and script. The four coefficients were independently reproduced from the same CSV snapshots.

## Statistical extension

Pearson correlation was calculated on population counts and geodesic distances; Spearman correlation was calculated as Pearson correlation of their ranks. Both coefficients were recalculated after excluding Ortahisar, the reference district and largest population observation.

| Sample | n | Pearson | Spearman |
|---|---:|---:|---:|
| All districts | 18 | -0.6593 | -0.6945 |
| Excluding Ortahisar | 17 | -0.5035 | -0.6373 |

Both coefficients are negative in the full sample and in the sensitivity analysis. Excluding Ortahisar weakens the association, particularly the Pearson coefficient, but does not reverse it. This suggests the observed pattern is not solely attributable to Ortahisar. The analysis is descriptive: it does not establish causation, statistical significance, or road-based accessibility. District-level aggregation and representative-point locations limit interpretation.

`correlation.png` is the supplied plot (converted from WebP to PNG); `correlation_statistics.csv` records the reproduced coefficients. Running `analysis.py` regenerates the plot and prints the coefficients.
