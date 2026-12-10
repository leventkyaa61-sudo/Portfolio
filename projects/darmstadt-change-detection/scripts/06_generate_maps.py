import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt
from rasterio.plot import plotting_extent
from matplotlib.colors import LinearSegmentedColormap

years = [2019, 2023, 2025]
records = []
datasets = {}
extents = {}

city = gpd.read_file(
    "data/darmstadt_boundary.geojson"
).to_crs("EPSG:32632")

# Custom academic colormaps
ndvi_cmap = LinearSegmentedColormap.from_list(
    "ndvi_custom",
    ["#8c510a", "#dfc27d", "#f6f5e9", "#80cdc1", "#01665e"],
    N=256
)

ndbi_cmap = LinearSegmentedColormap.from_list(
    "ndbi_custom",
    ["#2166ac", "#92c5de", "#f7f7f7", "#f4a582", "#b2182b"],
    N=256
)

def normalized_difference(a, b):
    denominator = a + b
    return np.divide(
        a - b,
        denominator,
        out=np.full_like(a, np.nan),
        where=np.abs(denominator) > 1e-6
    )

for year in years:

    print(f"Generating maps: {year}")

    with rasterio.open(f"data/sentinel_{year}.tif") as src:
        blue, green, red, nir, swir = src.read()
        profile = src.profile.copy()
        extent = plotting_extent(src)
        extents[year] = extent

    ndvi = normalized_difference(nir, red)
    ndbi = normalized_difference(swir, nir)

    rgb = np.stack([red, green, blue], axis=-1)
    valid = np.all(np.isfinite(rgb), axis=-1)

    rgb = np.clip(rgb / 0.30, 0, 1)
    rgb = np.nan_to_num(rgb) ** 0.8

    rgba = np.dstack([rgb, valid.astype(float)])

    datasets[year] = [rgba, ndvi, ndbi]

    profile.update(count=1)

    map_configs = [
        ("ndvi", ndvi, ndvi_cmap, "NDVI"),
        ("ndbi", ndbi, ndbi_cmap, "NDBI")
    ]

    for name, arr, cmap, label in map_configs:

        with rasterio.open(
            f"data/{name}_{year}.tif",
            "w", **profile
        ) as dst:
            dst.write(arr.astype("float32"), 1)

        fig, ax = plt.subplots(figsize=(8, 9))

        im = ax.imshow(
            arr,
            cmap=cmap,
            vmin=-1,
            vmax=1,
            extent=extent
        )

        city.boundary.plot(
            ax=ax,
            color="black",
            linewidth=0.6
        )

        ax.set_title(f"Darmstadt - {label} ({year})", fontsize=15)
        ax.set_axis_off()

        cbar = fig.colorbar(im, ax=ax, shrink=0.68)
        cbar.set_label(label, rotation=90)

        fig.text(
            0.5, 0.03,
            "Copernicus Sentinel-2 L2A | 20 m resolution",
            ha="center",
            fontsize=10
        )

        fig.savefig(
            f"maps/{name}_{year}.png",
            dpi=300,
            bbox_inches="tight"
        )
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 9))

    ax.imshow(rgba, extent=extent)
    city.boundary.plot(
        ax=ax,
        color="black",
        linewidth=0.6
    )

    ax.set_title(f"Darmstadt - True Color ({year})", fontsize=15)
    ax.set_axis_off()

    fig.text(
        0.5, 0.03,
        "Copernicus Sentinel-2 L2A | 20 m resolution",
        ha="center",
        fontsize=10
    )

    fig.savefig(
        f"maps/rgb_{year}.png",
        dpi=300,
        bbox_inches="tight"
    )
    plt.close(fig)

    records.append({
        "year": year,
        "mean_ndvi": np.nanmean(ndvi),
        "median_ndvi": np.nanmedian(ndvi),
        "mean_ndbi": np.nanmean(ndbi),
        "median_ndbi": np.nanmedian(ndbi)
    })

fig, axes = plt.subplots(3, 3, figsize=(15, 17))

for i, year in enumerate(years):
    rgb, ndvi, ndbi = datasets[year]
    extent = extents[year]

    axes[0, i].imshow(rgb, extent=extent)
    axes[1, i].imshow(ndvi, cmap=ndvi_cmap, vmin=-1, vmax=1, extent=extent)
    axes[2, i].imshow(ndbi, cmap=ndbi_cmap, vmin=-1, vmax=1, extent=extent)

    row_titles = ["RGB", "NDVI", "NDBI"]

    for j in range(3):
        city.boundary.plot(ax=axes[j, i], color="black", linewidth=0.4)
        axes[j, i].set_title(f"{year} - {row_titles[j]}", fontsize=13)
        axes[j, i].axis("off")

fig.suptitle(
    "Darmstadt | Multi-Temporal Earth Observation",
    fontsize=22
)

fig.tight_layout()

fig.savefig(
    "maps/darmstadt_comparison.png",
    dpi=250,
    bbox_inches="tight"
)

plt.close(fig)

df = pd.DataFrame(records)
df.to_csv("results/index_statistics.csv", index=False)

print("\nINDEX STATISTICS")
print(df.round(4).to_string(index=False))

print("\nALL MAPS GENERATED SUCCESSFULLY")
