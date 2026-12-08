import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt

from rasterio.plot import plotting_extent

source = "data/processed/berlin_multispectral.tif"

with rasterio.open(source) as src:
    data = src.read().astype(np.float32)
    profile = src.profile.copy()
    extent = plotting_extent(src)
    crs = src.crs

valid = np.all(data > 0, axis=0)

data /= 10000.0

blue, green, red, nir, swir = data

berlin = gpd.read_file(
    "data/raw/berlin_boundary.geojson"
).to_crs(crs)

def normalized_difference(a, b):
    result = np.full(a.shape, np.nan, dtype=np.float32)
    denominator = a + b

    np.divide(
        a - b,
        denominator,
        out=result,
        where=valid & (denominator != 0)
    )

    return result

indices = {
    "NDVI": (normalized_difference(nir, red), "RdYlGn"),
    "NDWI": (normalized_difference(green, nir), "RdYlBu"),
    "NDBI": (normalized_difference(swir, nir), "RdBu_r")
}

profile.update(
    count=1,
    dtype="float32",
    nodata=-9999,
    compress="deflate"
)

statistics = []

for name, (array, cmap) in indices.items():

    print("\nCalculating:", name, flush=True)

    output = np.where(
        np.isfinite(array), array, -9999
    ).astype(np.float32)

    with rasterio.open(
        f"data/processed/berlin_{name.lower()}.tif",
        "w",
        **profile
    ) as dst:
        dst.write(output, 1)
        dst.set_band_description(1, name)

    values = array[np.isfinite(array)]

    statistics.append({
        "Index": name,
        "Minimum": float(values.min()),
        "Maximum": float(values.max()),
        "Mean": float(values.mean()),
        "Median": float(np.median(values)),
        "Std": float(values.std()),
        "Valid_pixels": len(values)
    })

    fig, ax = plt.subplots(figsize=(12, 10))

    image = ax.imshow(
        array[::3, ::3],
        cmap=cmap,
        vmin=-1,
        vmax=1,
        extent=extent
    )

    berlin.boundary.plot(
        ax=ax,
        color="black",
        linewidth=0.5
    )

    ax.set_title(
        f"Berlin | {name}\n17 June 2021",
        fontsize=16
    )

    ax.set_xlabel("Easting (m)")
    ax.set_ylabel("Northing (m)")
    ax.set_aspect("equal")

    fig.colorbar(
        image,
        ax=ax,
        shrink=0.75,
        label=name
    )

    plt.savefig(
        f"maps/berlin_{name.lower()}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

df = pd.DataFrame(statistics)

df.to_csv(
    "outputs/spectral_index_statistics.csv",
    index=False
)

print("\nSpectral Index Statistics:")
print(df.round(4).to_string(index=False))

print("\nAll spectral indices completed successfully.")
