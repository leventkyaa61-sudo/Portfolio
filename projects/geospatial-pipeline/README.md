# Spatial Data Engineering and Population Analysis of Trabzon
Completed AI-assisted demonstration, December 2026. Data year: 2025.

Run `python -m pip install -r requirements.txt`, then `python analysis.py` from this directory. The script validates the two snapshots, joins by standardized district name, verifies the population total, computes WGS84 ellipsoidal geodesic distances, builds SQLite with an R-tree index, executes SQL queries and exports CSV, GeoJSON and charts.

Sources (accessed 7 December 2026):
- Turkey Administrative Divisions Dataset, Open Admin Data, CC BY 4.0, https://github.com/open-admin-data/turkey-administrative-divisions/blob/master/data/all-flat.csv (Trabzon district subset; names standardized, coordinates unchanged). https://creativecommons.org/licenses/by/4.0/
- TÜİK ADNKS 2025 district counts as reproduced by TurkiyeMap, https://turkiyemap.org/il/trabzon ; manually transcribed numeric facts.

Limitations: point locations are dataset representative points, not necessarily district seats or verified geometric centroids. Distance is not road distance or population-weighted accessibility. Population is aggregated by district, not located at each point. PostGIS was not available; SQLite/R-tree was actually executed. Input acquisition was manual; processing is automated. This is a new AI-assisted demonstration, not historical coursework or an independently conducted student research project.
