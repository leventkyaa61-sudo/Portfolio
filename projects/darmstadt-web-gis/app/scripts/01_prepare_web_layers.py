import json
import numpy as np
import rasterio
import matplotlib.pyplot as plt

from pathlib import Path
from PIL import Image
from rasterio.warp import (
    calculate_default_transform,
    reproject,
    transform_bounds,
    Resampling
)
from rasterio.transform import array_bounds
from matplotlib.colors import LinearSegmentedColormap

source = Path.home() / "Desktop/Darmstadt_Change_Detection/data"

years = [2019, 2023, 2025]
periods = [(2019, 2023), (2023, 2025), (2019, 2025)]

ndvi_cmap = LinearSegmentedColormap.from_list(
    "ndvi",
    ["#8c510a", "#dfc27d", "#f6f5e9",
     "#80cdc1", "#01665e"]
)

ndbi_cmap = LinearSegmentedColormap.from_list(
    "ndbi",
    ["#2166ac", "#92c5de", "#f7f7f7",
     "#f4a582", "#b2182b"]
)

ndvi_change_cmap = LinearSegmentedColormap.from_list(
    "ndvi_change",
    ["#8c2d04", "#ec9d63", "#f7f7f7",
     "#80cdc1", "#01665e"]
)

with rasterio.open(source / "sentinel_2019.tif") as src:

    reference = (
        src.crs, src.transform,
        src.width, src.height
    )

    transform, width, height = calculate_default_transform(
        src.crs,
        "EPSG:3857",
        src.width,
        src.height,
        *src.bounds
    )

west, south, east, north = transform_bounds(
    "EPSG:3857",
    "EPSG:4326",
    *array_bounds(height, width, transform)
)

manifest = {
    "display_crs": "EPSG:3857",
    "source_crs": "EPSG:32632",
    "source_resolution_m": 20,
    "bounds": [[south, west], [north, east]],
    "layers": []
}

def warp(path, band=1):

    with rasterio.open(path) as src:

        grid = (
            src.crs, src.transform,
            src.width, src.height
        )

        if grid != reference:
            raise ValueError(f"Grid mismatch: {path.name}")

        arr = np.full(
            (height, width),
            np.nan,
            dtype="float32"
        )

        reproject(
            source=src.read(band),
            destination=arr,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=src.nodata,
            dst_transform=transform,
            dst_crs="EPSG:3857",
            dst_nodata=np.nan,
            resampling=Resampling.nearest
        )

    return arr

def save_layer(name, rgba, label, limits=None):

    path = f"assets/{name}.png"

    Image.fromarray(
        (np.clip(rgba, 0, 1) * 255).astype("uint8")
    ).save(path)

    manifest["layers"].append({
        "id": name,
        "label": label,
        "file": path,
        "limits": limits
    })

    print("CREATED:", path)

def save_index(name, cmap, vmin, vmax, label):

    arr = warp(source / f"{name}.tif")
    valid = np.isfinite(arr)

    normalized = np.clip(
        (arr - vmin) / (vmax - vmin),
        0, 1
    )

    rgba = cmap(np.nan_to_num(normalized))
    rgba[:, :, 3] = valid.astype(float)

    save_layer(name, rgba, label, [vmin, vmax])

for year in years:

    path = source / f"sentinel_{year}.tif"

    rgb = np.stack([
        warp(path, 3),
        warp(path, 2),
        warp(path, 1)
    ], axis=-1)

    valid = np.all(np.isfinite(rgb), axis=-1)

    rgb = np.clip(rgb / 0.30, 0, 1)
    rgb = np.nan_to_num(rgb) ** 0.8

    rgba = np.dstack([
        rgb,
        valid.astype(float)
    ])

    save_layer(
        f"rgb_{year}", rgba,
        f"True Color {year}"
    )

    save_index(
        f"ndvi_{year}",
        ndvi_cmap, -1, 1,
        f"NDVI {year}"
    )

    save_index(
        f"ndbi_{year}",
        ndbi_cmap, -1, 1,
        f"NDBI {year}"
    )

for start, end in periods:

    save_index(
        f"delta_ndvi_{start}_{end}",
        ndvi_change_cmap,
        -0.5, 0.5,
        f"NDVI Change {start}-{end}"
    )

    save_index(
        f"delta_ndbi_{start}_{end}",
        ndbi_cmap,
        -0.5, 0.5,
        f"NDBI Change {start}-{end}"
    )

Path("data/layers.json").write_text(
    json.dumps(manifest, indent=2)
)

print("\nDisplay CRS: EPSG:3857")
print("Total web layers:", len(manifest["layers"]))
print("WEB GIS DATA PREPARATION COMPLETED")
