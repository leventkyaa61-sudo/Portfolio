import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt

from rasterio.plot import plotting_extent
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator

years = [2019, 2023, 2025]
periods = [(2019, 2023), (2023, 2025), (2019, 2025)]

city = gpd.read_file(
    "data/darmstadt_boundary.geojson"
).to_crs("EPSG:32632")

data = {}
records = []
reference = None

for index in ["ndvi", "ndbi"]:
    for year in years:

        with rasterio.open(
            f"data/{index}_{year}.tif"
        ) as src:

            grid = (
                src.crs, src.transform,
                src.width, src.height
            )

            if reference is None:
                reference = grid
            elif grid != reference:
                raise ValueError("Raster grids do not match.")

            data[index, year] = src.read(1)
            profile = src.profile.copy()
            extent = plotting_extent(src)

common = np.logical_and.reduce([
    np.isfinite(arr) for arr in data.values()
])

pixel_area = abs(
    profile["transform"].a * profile["transform"].e
) / 1e6

total_pixels = int(common.sum())
total_area = total_pixels * pixel_area

print("Common valid pixels:", total_pixels)
print("Common study area (km2):", round(total_area, 3))

if total_pixels == 0:
    raise ValueError("No common valid pixels.")

ndvi_cmap = LinearSegmentedColormap.from_list(
    "vegetation_change",
    ["#8c2d04", "#ec9d63", "#f7f7f7",
     "#80cdc1", "#01665e"]
)

ndbi_cmap = LinearSegmentedColormap.from_list(
    "builtup_change",
    ["#2166ac", "#92c5de", "#f7f7f7",
     "#f4a582", "#b2182b"]
)

threshold = 0.10

fig, axes = plt.subplots(
    2, 3, figsize=(16, 12),
    layout="constrained"
)

for i, index in enumerate(["ndvi", "ndbi"]):

    cmap = ndvi_cmap if index == "ndvi" else ndbi_cmap

    for j, (start, end) in enumerate(periods):

        delta = data[index, end] - data[index, start]
        delta[~common] = np.nan

        decrease = common & (delta < -threshold)
        increase = common & (delta > threshold)

        stable = common & (
            np.abs(delta) <= threshold
        )

        records.append({
            "index": index.upper(),
            "period": f"{start}-{end}",
            "common_area_km2": total_area,
            "mean_change": np.nanmean(delta),
            "decrease_km2": decrease.sum()*pixel_area,
            "stable_km2": stable.sum()*pixel_area,
            "increase_km2": increase.sum()*pixel_area,
            "decrease_pct": decrease.sum()/total_pixels*100,
            "stable_pct": stable.sum()/total_pixels*100,
            "increase_pct": increase.sum()/total_pixels*100
        })

        with rasterio.open(
            f"data/delta_{index}_{start}_{end}.tif",
            "w", **profile
        ) as dst:
            dst.write(delta.astype("float32"), 1)

        ax = axes[i, j]

        im = ax.imshow(
            delta,
            cmap=cmap,
            vmin=-0.5,
            vmax=0.5,
            extent=extent
        )

        city.boundary.plot(
            ax=ax,
            color="#334155",
            linewidth=0.5
        )

        ax.set_title(
            f"{index.upper()} | {start}-{end}",
            fontsize=14
        )

        ax.set_axis_off()

    fig.colorbar(
        im,
        ax=axes[i, :].tolist(),
        orientation="horizontal",
        shrink=0.65,
        pad=0.02,
        extend="both",
        label=f"Change in {index.upper()}"
    )

fig.suptitle(
    "Darmstadt | Spatio-Temporal Change Analysis",
    fontsize=23
)

fig.savefig(
    "maps/darmstadt_change_detection.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

df = pd.DataFrame(records)

df.to_csv(
    "results/change_statistics.csv",
    index=False
)

print("\nCHANGE DETECTION RESULTS")
print(df.round(4).to_string(index=False))

print("\nCHANGE DETECTION COMPLETED")
