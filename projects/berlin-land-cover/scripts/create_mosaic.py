import json
import math
from pathlib import Path

import numpy as np
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt

from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import geometry_mask

CRS = "EPSG:32633"
RES = 10

root = Path("data/raw/sentinel_20210617")

metadata = json.loads(
    (root / "metadata.json").read_text()
)

metadata.sort(key=lambda x: x["cloud_cover"])

berlin = gpd.read_file(
    "data/raw/berlin_boundary.geojson"
).to_crs(CRS)

xmin, ymin, xmax, ymax = berlin.total_bounds

xmin = math.floor(xmin / RES) * RES
ymin = math.floor(ymin / RES) * RES
xmax = math.ceil(xmax / RES) * RES
ymax = math.ceil(ymax / RES) * RES

width = int((xmax - xmin) / RES)
height = int((ymax - ymin) / RES)

transform = from_origin(
    xmin, ymax, RES, RES
)

inside = geometry_mask(
    berlin.geometry,
    out_shape=(height, width),
    transform=transform,
    invert=True
)

bands = ["B02", "B03", "B04", "B08", "B11"]

mosaic = np.zeros(
    (5, height, width),
    dtype=np.uint16
)

filled = np.zeros(
    (height, width),
    dtype=bool
)

def warp_band(path):

    output = np.zeros(
        (height, width),
        dtype=np.uint16
    )

    with rasterio.open(path) as src:

        reproject(
            source=rasterio.band(src, 1),
            destination=output,
            src_nodata=0,
            dst_nodata=0,
            dst_transform=transform,
            dst_crs=CRS,
            resampling=Resampling.nearest,
            num_threads=2
        )

    return output

for item in metadata:

    print("Processing:", item["id"], flush=True)

    scl = warp_band(item["assets"]["SCL"])

    valid = (
        np.isin(scl, [4, 5, 6])
        & inside
        & ~filled
    )

    arrays = [
        warp_band(item["assets"][band])
        for band in bands
    ]

    for array in arrays:
        valid &= array > 0

    for i, array in enumerate(arrays):
        mosaic[i][valid] = array[valid]

    filled |= valid

    print(
        "Valid pixels added:",
        np.count_nonzero(valid),
        flush=True
    )

coverage = (
    filled.sum() / inside.sum()
) * 100

print(f"Valid pixel coverage: {coverage:.2f}%")

output = "data/processed/berlin_multispectral.tif"

with rasterio.open(
    output,
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=5,
    dtype="uint16",
    crs=CRS,
    transform=transform,
    nodata=0,
    compress="deflate",
    tiled=True
) as dst:

    dst.write(mosaic)

    for i, band in enumerate(bands, 1):
        dst.set_band_description(i, band)

# RGB visualization

rgb = mosaic[[2, 1, 0], ::3, ::3]
rgb = np.moveaxis(rgb, 0, -1).astype(np.float32)

mask = filled[::3, ::3]

if not mask.any():
    raise ValueError("No valid pixels found.")

for i in range(3):

    values = rgb[:, :, i][mask]
    low, high = np.percentile(values, [2, 98])

    rgb[:, :, i] = np.clip(
        (rgb[:, :, i] - low)
        / max(high - low, 1),
        0, 1
    )

rgb[~mask] = 1

fig, ax = plt.subplots(figsize=(12, 10))

ax.imshow(
    rgb,
    extent=[xmin, xmax, ymin, ymax]
)

berlin.boundary.plot(
    ax=ax,
    color="black",
    linewidth=0.5
)

ax.set_title(
    "Berlin | Sentinel-2 True Color Composite\n"
    "17 June 2021"
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.set_aspect("equal")

plt.savefig(
    "maps/berlin_rgb.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Mosaic completed successfully.")
print("RGB map saved successfully.")
