import json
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

xmin, ymin, xmax, ymax = city.total_bounds

res = 20
xmin = np.floor(xmin / res) * res
ymax = np.ceil(ymax / res) * res

width = int(np.ceil((xmax-xmin)/res))
height = int(np.ceil((ymax-ymin)/res))

transform = from_origin(xmin, ymax, res, res)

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

quality = pd.read_csv("results/scene_quality.csv")

selected = quality.sort_values(
    "valid_pct", ascending=False
).drop_duplicates("year").sort_values("year")

selected.to_csv(
    "results/selected_scenes.csv", index=False
)

bands = ["blue", "green", "red", "nir", "swir16"]

def read_band(asset, method, nodata):
    with rasterio.open(asset.href) as src:
        with WarpedVRT(
            src,
            crs="EPSG:32632",
            transform=transform,
            width=width,
            height=height,
            src_nodata=0,
            nodata=nodata,
            dtype="float32",
            resampling=method
        ) as vrt:
            return vrt.read(1)

for _, row in selected.iterrows():
    year = int(row["year"])
    item = collection.get_item(row["scene_id"])

    print(f"\nPROCESSING {year}", flush=True)

    with open(f"data/metadata_{year}.json", "w") as f:
        json.dump(item.to_dict(), f, indent=2)

    scl = read_band(
        item.assets["scl"],
        Resampling.nearest,
        0
    )

    valid = np.isin(scl, [4, 5, 6]) & inside
    arrays = []

    for band in bands:
        asset = item.assets[band]
        meta = asset.extra_fields["raster:bands"][0]

        scale = meta["scale"]
        offset = meta.get("offset", 0)
        if item.properties.get(
            "earthsearch:boa_offset_applied"
        ) is True:
            offset = 0.0

        print(
            f"  {band}: scale={scale}, offset={offset}",
            flush=True
        )

        raw = read_band(
            asset,
            Resampling.average,
            np.nan
        )

        arr = raw * scale + offset
        arr[~valid] = np.nan
        arrays.append(arr)

    stack = np.stack(arrays).astype("float32")

    common = valid & np.all(np.isfinite(stack), axis=0)
    stack[:, ~common] = np.nan

    with rasterio.open(
        f"data/sentinel_{year}.tif",
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=len(bands),
        dtype="float32",
        crs="EPSG:32632",
        transform=transform,
        nodata=np.nan,
        compress="deflate"
    ) as dst:
        dst.write(stack)

        for i, band in enumerate(bands, 1):
            dst.set_band_description(i, band)

    print("Valid pixels:", int(common.sum()))
    print(f"Saved: data/sentinel_{year}.tif")

print("\nALL YEARS COMPLETED")
