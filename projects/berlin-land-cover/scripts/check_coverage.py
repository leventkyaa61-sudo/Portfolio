from pystac_client import Client
from shapely.geometry import box, shape
from shapely.ops import unary_union, transform
from pyproj import Transformer
from collections import defaultdict
import pandas as pd

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

bbox = [13.08, 52.33, 13.77, 52.68]

search = catalog.search(
    collections=["sentinel-2-l2a"],
    bbox=bbox,
    datetime="2021-06-01/2021-08-31",
    query={"eo:cloud_cover": {"lt": 10}}
)

project = Transformer.from_crs(
    "EPSG:4326", "EPSG:3035",
    always_xy=True
).transform

aoi = transform(project, box(*bbox))

groups = defaultdict(list)

for item in search.items():
    groups[str(item.datetime.date())].append(item)

results = []

for date, items in sorted(groups.items()):

    footprints = [
        transform(project, shape(item.geometry))
        for item in items
    ]

    merged = unary_union(footprints)

    coverage = (
        merged.intersection(aoi).area
        / aoi.area
    ) * 100

    clouds = [
        item.properties["eo:cloud_cover"]
        for item in items
    ]

    results.append({
        "Date": date,
        "Scenes": len(items),
        "Coverage_percent": round(coverage, 2),
        "Mean_scene_cloud_percent": round(
            sum(clouds) / len(clouds), 2
        )
    })

df = pd.DataFrame(results)

df = df.sort_values(
    ["Coverage_percent", "Mean_scene_cloud_percent"],
    ascending=[False, True]
)

print(df.to_string(index=False))

df.to_csv(
    "outputs/sentinel_coverage.csv",
    index=False
)

print("\nCoverage analysis completed.")
