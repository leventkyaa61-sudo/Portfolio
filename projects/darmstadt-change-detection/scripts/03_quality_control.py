import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from pystac_client import Client

city = gpd.read_file(
    "data/darmstadt_boundary.geojson"
).to_crs("EPSG:32632")

print("City area:", round(city.area.sum()/1e6, 2), "km2")

xmin, ymin, xmax, ymax = city.total_bounds

resolution = 20
xmin = np.floor(xmin / 20) * 20
ymax = np.ceil(ymax / 20) * 20

width = int(np.ceil((xmax-xmin)/resolution))
height = int(np.ceil((ymax-ymin)/resolution))

transform = from_origin(
    xmin, ymax, resolution, resolution
)

inside = geometry_mask(
    city.geometry,
    out_shape=(height, width),
    transform=transform,
    invert=True
)

catalog = Client.open(
    "https://earth-search.aws.element84.com/v1"
)

collection = catalog.get_collection("sentinel-2-l2a")

df = pd.read_csv("results/sentinel_candidates.csv")
df = df[pd.to_datetime(df["date"]).dt.month == 6]

records = []

for _, row in df.iterrows():

    item = collection.get_item(row["scene_id"])

    print("\nChecking:", item.id, flush=True)

    with rasterio.open(item.assets["scl"].href) as src:
        with WarpedVRT(
            src,
            crs="EPSG:32632",
            transform=transform,
            width=width,
            height=height,
            nodata=0,
            resampling=Resampling.nearest
        ) as vrt:
            scl = vrt.read(1)

    valid = np.isin(scl, [4, 5, 6]) & inside
    clouds = np.isin(scl, [8, 9, 10]) & inside
    shadows = (scl == 3) & inside
    coverage = (scl != 0) & inside

    total = inside.sum()

    records.append({
        "year": row["year"],
        "date": row["date"],
        "scene_id": item.id,
        "coverage_pct": coverage.sum()/total*100,
        "valid_pct": valid.sum()/total*100,
        "cloud_pct": clouds.sum()/total*100,
        "shadow_pct": shadows.sum()/total*100
    })

    print("Valid pixels:",
          round(valid.sum()/total*100, 2), "%")

results = pd.DataFrame(records)
results = results.sort_values(
    ["year", "valid_pct"],
    ascending=[True, False]
)

results.to_csv(
    "results/scene_quality.csv", index=False
)

print("\nQUALITY CONTROL RESULTS")
print(results.round(3).to_string(index=False))
print("\nQuality control completed.")
