import numpy as np
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt

from rasterio.plot import plotting_extent
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": "#243447",
    "axes.titlecolor": "#243447",
    "figure.facecolor": "white",
    "savefig.facecolor": "white"
})

city = gpd.read_file(
    "data/darmstadt_boundary.geojson"
).to_crs("EPSG:32632")

periods = [
    (2019, 2023),
    (2023, 2025),
    (2019, 2025)
]

ndvi_cmap = LinearSegmentedColormap.from_list(
    "ndvi_change",
    ["#8c2d04", "#ec9d63", "#f7f7f7",
     "#80cdc1", "#01665e"]
)

ndbi_cmap = LinearSegmentedColormap.from_list(
    "ndbi_change",
    ["#2166ac", "#92c5de", "#f7f7f7",
     "#f4a582", "#b2182b"]
)

ndvi_cmap.set_bad((0, 0, 0, 0))
ndbi_cmap.set_bad((0, 0, 0, 0))

xmin, ymin, xmax, ymax = city.total_bounds

def add_north_arrow(ax):
    ax.annotate(
        "N",
        xy=(0.09, 0.95),
        xytext=(0.09, 0.83),
        xycoords="axes fraction",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
        arrowprops=dict(
            facecolor="#243447",
            edgecolor="#243447",
            width=2,
            headwidth=9
        )
    )

def add_scale_bar(ax):
    x = xmin
    y = ymin - 1100

    for i in range(2):
        ax.add_patch(plt.Rectangle(
            (x+i*2000, y),
            2000, 180,
            facecolor="#243447" if i == 0 else "white",
            edgecolor="#243447",
            linewidth=0.7
        ))

    for distance in [0, 2, 4]:
        ax.text(
            x+distance*1000, y-250,
            str(distance),
            ha="center", va="top",
            fontsize=9
        )

    ax.text(
        x+4500, y+90,
        "km", fontsize=9,
        va="center"
    )

fig = plt.figure(figsize=(16, 14))

gs = fig.add_gridspec(
    4, 3,
    height_ratios=[1, 0.065, 1, 0.065],
    left=0.045,
    right=0.955,
    top=0.85,
    bottom=0.13,
    hspace=0.22,
    wspace=0.06
)

fig.text(
    0.5, 0.965,
    "DARMSTADT, GERMANY",
    ha="center",
    fontsize=13,
    fontweight="bold",
    color="#64748b"
)

fig.text(
    0.5, 0.935,
    "Spatio-Temporal Analysis of Vegetation",
    ha="center",
    fontsize=23,
    fontweight="bold"
)

fig.text(
    0.5, 0.908,
    "and Built-Up Index Changes (2019–2025)",
    ha="center",
    fontsize=23,
    fontweight="bold"
)

fig.text(
    0.5, 0.877,
    "Sentinel-2 Multispectral Remote Sensing | NDVI & NDBI",
    ha="center",
    fontsize=12,
    color="#64748b"
)

letters = "abcdef"

for i, index in enumerate(["ndvi", "ndbi"]):

    cmap = ndvi_cmap if index == "ndvi" else ndbi_cmap

    for j, (start, end) in enumerate(periods):

        ax = fig.add_subplot(gs[i*2, j])

        path = f"data/delta_{index}_{start}_{end}.tif"

        with rasterio.open(path) as src:
            arr = src.read(1, masked=True)
            extent = plotting_extent(src)

        # Grey represents masked data inside the city.
        city.plot(
            ax=ax,
            color="#b8bdc5",
            edgecolor="none"
        )

        im = ax.imshow(
            arr,
            cmap=cmap,
            vmin=-0.5,
            vmax=0.5,
            extent=extent,
            interpolation="nearest"
        )

        city.boundary.plot(
            ax=ax,
            color="#475569",
            linewidth=0.6
        )

        letter = letters[i*3+j]

        ax.set_title(
            f"({letter})  {index.upper()} | {start}–{end}",
            fontsize=14,
            fontweight="medium",
            pad=8
        )

        ax.set_xlim(xmin-1500, xmax+1500)
        ax.set_ylim(ymin-2100, ymax+1000)
        ax.set_aspect("equal")
        ax.set_axis_off()

        if i == 0 and j == 0:
            add_north_arrow(ax)
            add_scale_bar(ax)

    cax = fig.add_subplot(gs[i*2+1, :])

    cbar = fig.colorbar(
        im,
        cax=cax,
        orientation="horizontal",
        extend="both",
        ticks=[-0.5, -0.25, 0, 0.25, 0.5]
    )

    cbar.outline.set_linewidth(0.5)

    label = (
        "Vegetation index change (ΔNDVI)"
        if index == "ndvi"
        else "Built-up index change (ΔNDBI)"
    )

    cbar.set_label(label, fontsize=11)

    cax.text(
        0, -1.4, "Decrease",
        transform=cax.transAxes,
        ha="left",
        fontsize=10
    )

    cax.text(
        1, -1.4, "Increase",
        transform=cax.transAxes,
        ha="right",
        fontsize=10
    )

fig.legend(
    handles=[
        Patch(
            facecolor="#b8bdc5",
            edgecolor="#64748b",
            label="Masked / NoData"
        ),
        Patch(
            facecolor="#f7f7f7",
            edgecolor="#64748b",
            label="Near-zero spectral change"
        )
    ],
    loc="lower center",
    bbox_to_anchor=(0.5, 0.078),
    ncol=2,
    frameon=False
)

fig.text(
    0.5, 0.062,
    "Acquisition dates: 29 Jun 2019 | 13 Jun 2023 | 19 Jun 2025",
    ha="center",
    fontsize=10
)

fig.text(
    0.5, 0.043,
    "Data: Copernicus Sentinel-2 L2A | Earth Search | "
    "Boundary: © OpenStreetMap contributors",
    ha="center",
    fontsize=9,
    color="#64748b"
)

fig.text(
    0.5, 0.027,
    "CRS: WGS 84 / UTM Zone 32N (EPSG:32632) | "
    "Spatial resolution: 20 m | Arrow: grid north",
    ha="center",
    fontsize=9,
    color="#64748b"
)

fig.text(
    0.5, 0.012,
    "Spectral index changes do not independently "
    "confirm land-cover conversion.",
    ha="center",
    fontsize=9,
    color="#64748b"
)

fig.savefig(
    "maps/darmstadt_change_professional.png",
    dpi=300,
    bbox_inches="tight"
)

fig.savefig(
    "maps/darmstadt_change_professional.pdf",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Professional map generated successfully.")
print("PNG and PDF files saved in maps folder.")
