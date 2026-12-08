import requests
import geopandas as gpd
import matplotlib.pyplot as plt
import xml.etree.ElementTree as ET

url = "https://gdi.berlin.de/services/wfs/alkis_land"

response = requests.get(url, params={
    "service": "WFS",
    "version": "2.0.0",
    "request": "GetCapabilities"
}, timeout=60)

response.raise_for_status()

root = ET.fromstring(response.content)

layer = root.find(".//{*}FeatureType/{*}Name").text

print("Layer:", layer)

response = requests.get(url, params={
    "service": "WFS",
    "version": "2.0.0",
    "request": "GetFeature",
    "typeNames": layer,
    "outputFormat": "application/json",
    "srsName": "EPSG:4326"
}, timeout=120)

response.raise_for_status()

berlin = gpd.GeoDataFrame.from_features(
    response.json()["features"],
    crs="EPSG:4326"
)

berlin = berlin.dissolve().reset_index(drop=True)

berlin.to_file(
    "data/raw/berlin_boundary.geojson",
    driver="GeoJSON"
)

berlin_utm = berlin.to_crs("EPSG:25833")

area = berlin_utm.area.sum() / 1e6

print(f"Berlin area: {area:.2f} km2")

fig, ax = plt.subplots(figsize=(10, 10))

berlin_utm.plot(
    ax=ax,
    color="lightblue",
    edgecolor="black"
)

ax.set_title("Berlin - Study Area")
ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.set_aspect("equal")

plt.savefig(
    "maps/berlin_boundary.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Boundary saved successfully.")
