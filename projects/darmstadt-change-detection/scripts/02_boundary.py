import requests
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import shape

response = requests.get(
    "https://nominatim.openstreetmap.org/search",
    params={
        "q": "Darmstadt, Hessen, Germany",
        "format": "jsonv2",
        "polygon_geojson": 1,
        "countrycodes": "de",
        "limit": 5
    },
    headers={
        "User-Agent": "DarmstadtAcademicResearch/1.0"
    },
    timeout=60
)

response.raise_for_status()

candidates = [
    r for r in response.json()
    if r.get("category") == "boundary"
    and r.get("type") == "administrative"
    and r.get("name") == "Darmstadt"
    and r.get("geojson", {}).get("type")
    in ["Polygon", "MultiPolygon"]
]

if len(candidates) != 1:
    raise RuntimeError("City boundary needs verification.")

result = candidates[0]
geometry = shape(result["geojson"])

gdf = gpd.GeoDataFrame(
    {"name": ["Darmstadt"]},
    geometry=[geometry],
    crs="EPSG:4326"
)

gdf.to_file(
    "data/darmstadt_boundary.geojson",
    driver="GeoJSON"
)

utm = gdf.to_crs("EPSG:32632")
area = utm.geometry.area.sum() / 1e6

print("Boundary downloaded successfully.")
print("Area (km2):", round(area, 2))
print("Bounding box:", gdf.total_bounds)

fig, ax = plt.subplots(figsize=(8, 8))
utm.plot(
    ax=ax,
    color="#90c4a4",
    edgecolor="#173d2d"
)

ax.set_title("Darmstadt - Study Area")
ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

fig.text(
    0.1, 0.02,
    "Boundary data: © OpenStreetMap contributors"
)

plt.savefig(
    "maps/darmstadt_boundary.png",
    dpi=300,
    bbox_inches="tight"
)

print("Boundary map saved.")
