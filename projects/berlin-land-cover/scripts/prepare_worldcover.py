import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt
import planetary_computer

from pystac_client import Client
from rasterio.vrt import WarpedVRT
from rasterio.warp import Resampling
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

item = catalog.get_collection(
    "esa-worldcover"
).get_item(
    "ESA_WorldCover_10m_2021_v200_N51E012"
)

signed = planetary_computer.sign(item)

with rasterio.open(
    "data/processed/berlin_multispectral.tif"
) as ref:
    profile = ref.profile.copy()
    extent = plotting_extent(ref)
    valid = ref.read_masks(1) > 0

berlin = gpd.read_file(
    "data/raw/berlin_boundary.geojson"
).to_crs(profile["crs"])

inside = geometry_mask(
    berlin.geometry,
    out_shape=(profile["height"], profile["width"]),
    transform=profile["transform"],
    invert=True
)

print("Reading WorldCover data...", flush=True)

with rasterio.open(signed.assets["map"].href) as src:
    with WarpedVRT(
        src,
        crs=profile["crs"],
        transform=profile["transform"],
        width=profile["width"],
        height=profile["height"],
        resampling=Resampling.nearest,
        nodata=0
    ) as vrt:
        labels = vrt.read(1).astype(np.uint8)

labels[~inside] = 0

profile.update(
    count=1,
    dtype="uint8",
    nodata=0,
    compress="deflate"
)

with rasterio.open(
    "data/processed/berlin_worldcover.tif",
    "w",
    **profile
) as dst:
    dst.write(labels, 1)

classes = {
    10: ("Tree cover", "#006400"),
    20: ("Shrubland", "#ffbb22"),
    30: ("Grassland", "#ffff4c"),
    40: ("Cropland", "#f096ff"),
    50: ("Built-up", "#fa0000"),
    60: ("Bare ground", "#b4b4b4"),
    70: ("Snow and ice", "#f0f0f0"),
    80: ("Water", "#0064c8"),
    90: ("Herbaceous wetland", "#0096a0"),
    95: ("Mangroves", "#00cf75"),
    100: ("Moss and lichen", "#fae6a0")
}

rows = []
display = np.zeros(labels.shape, dtype=np.uint8)
colors = ["white"]
legend = []

for i, (code, (name, color)) in enumerate(
    classes.items(), 1
):
    mask = labels == code
    count = int(mask.sum())

    if count == 0:
        continue

    display[mask] = len(colors)
    colors.append(color)

    legend.append(
        Patch(facecolor=color, label=name)
    )

    rows.append({
        "Code": code,
        "Class": name,
        "Pixels": count,
        "Valid_training_pixels": int(
            (mask & valid).sum()
        ),
        "Area_km2": count * 0.0001,
        "Percent_of_Berlin": (
            count / inside.sum() * 100
        )
    })

df = pd.DataFrame(rows)

df.to_csv(
    "outputs/worldcover_class_statistics.csv",
    index=False
)

print(df.round(3).to_string(index=False))

fig, ax = plt.subplots(figsize=(13, 10))

ax.imshow(
    display[::3, ::3],
    cmap=ListedColormap(colors),
    vmin=0,
    vmax=len(colors)-1,
    interpolation="nearest",
    extent=extent
)

berlin.boundary.plot(
    ax=ax,
    color="black",
    linewidth=0.5
)

ax.legend(
    handles=legend,
    loc="upper left",
    bbox_to_anchor=(1.01, 1)
)

ax.set_title(
    "Berlin | ESA WorldCover 2021\n"
    "Reference Land Cover Map"
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.set_aspect("equal")

plt.savefig(
    "maps/berlin_worldcover.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nWorldCover preparation completed.")
