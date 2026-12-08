import numpy as np
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt

from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent

with rasterio.open(
    "data/processed/berlin_svm.tif"
) as src:
    svm = src.read(1)
    extent = plotting_extent(src)
    crs = src.crs
    transform = src.transform

with rasterio.open(
    "data/processed/berlin_worldcover.tif"
) as src:
    esa = src.read(1)

    assert src.crs == crs
    assert src.transform == transform
    assert esa.shape == svm.shape

berlin = gpd.read_file(
    "data/raw/berlin_boundary.geojson"
).to_crs(crs)

inside = geometry_mask(
    berlin.geometry,
    out_shape=svm.shape,
    transform=transform,
    invert=True
)

classes = {
    10: ("Tree cover", "#176B42"),
    30: ("Grassland", "#D5D96B"),
    40: ("Cropland", "#D6A1DA"),
    50: ("Built-up", "#CB5948"),
    80: ("Water", "#2878B5")
}

common = (
    inside
    & np.isin(esa, list(classes))
    & np.isin(svm, list(classes))
)

colors = ["white", "#d9d9d9"]
colors += [v[1] for v in classes.values()]

cmap = ListedColormap(colors)

fig, axes = plt.subplots(
    1, 2, figsize=(18, 10)
)

for ax, data, title in zip(
    axes,
    [esa, svm],
    ["A. ESA WorldCover 2021",
     "B. SVM Classification"]
):

    display = np.zeros(
        data.shape, dtype=np.uint8
    )

    display[inside] = 1

    for i, code in enumerate(classes, 2):
        display[(data == code) & common] = i

    ax.imshow(
        display,
        cmap=cmap,
        vmin=0,
        vmax=6,
        extent=extent,
        interpolation="nearest"
    )

    berlin.boundary.plot(
        ax=ax,
        color="#263238",
        linewidth=0.5
    )

    ax.set_title(
        title, fontsize=16,
        fontweight="bold"
    )

    ax.annotate(
        "N (grid)",
        xy=(0.94, 0.96),
        xytext=(0.94, 0.84),
        xycoords="axes fraction",
        ha="center",
        arrowprops=dict(
            arrowstyle="-|>",
            color="black",
            lw=2
        )
    )

    xmin, xmax, ymin, ymax = extent

    x = xmin + 1500
    y = ymin + 1000

    ax.plot(
        [x, x+5000],
        [y, y],
        color="black",
        linewidth=3
    )

    ax.text(
        x+2500, y+500,
        "5 km",
        ha="center",
        fontsize=10
    )

    ax.set_aspect("equal")
    ax.axis("off")

legend = [
    Patch(facecolor=color, label=name)
    for name, color in classes.values()
]

legend.append(
    Patch(
        facecolor="#d9d9d9",
        label="Excluded / no data"
    )
)

fig.legend(
    handles=legend,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.10),
    ncol=6,
    frameon=False,
    fontsize=12
)

fig.suptitle(
    "LAND COVER CLASSIFICATION OF BERLIN",
    fontsize=24,
    fontweight="bold",
    y=0.96
)

fig.text(
    0.5, 0.90,
    "Sentinel-2 | 17 June 2021 | "
    "Support Vector Machine",
    ha="center",
    fontsize=14
)

fig.text(
    0.5, 0.06,
    "Common valid area: 869.80 km2 | "
    "Map agreement: 77.75% | "
    "Grid: 10 m",
    ha="center",
    fontsize=11
)

fig.text(
    0.5, 0.03,
    "Sources: Copernicus Sentinel-2, "
    "ESA WorldCover 2021, Geoportal Berlin | "
    "CRS: EPSG:32633",
    ha="center",
    fontsize=10
)

plt.subplots_adjust(
    top=0.87,
    bottom=0.16,
    wspace=0.05
)

plt.savefig(
    "maps/berlin_final_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Final academic map saved successfully.")
