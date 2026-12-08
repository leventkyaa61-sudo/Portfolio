import numpy as np
import pandas as pd
import rasterio
import requests
import matplotlib.pyplot as plt

from pathlib import Path
from PIL import Image
from io import BytesIO
from pyproj import Transformer
from matplotlib.patches import Rectangle

rng = np.random.default_rng(2026)

folder = Path("outputs/validation")
folder.mkdir(parents=True, exist_ok=True)

test = pd.read_csv("outputs/test_samples.csv")

with rasterio.open(
    "data/processed/berlin_multispectral.tif"
) as src:
    valid = src.read_masks(1) > 0
    height, width = src.shape
    transform = src.transform
    crs = src.crs

rows = np.arange(height)
cols = np.arange(width)

ncols = (width + 199) // 200

groups = (
    (rows[:, None] // 200) * ncols
    + cols[None, :] // 200
)

eligible = valid & np.isin(
    groups, test["block"].unique()
)

eligible &= (
    (rows[:, None] % 200 >= 10)
    & (rows[:, None] % 200 < 190)
    & (cols[None, :] % 200 >= 10)
    & (cols[None, :] % 200 < 190)
)

# Exclude previously evaluated test samples

eligible[
    test["row"].to_numpy(),
    test["col"].to_numpy()
] = False

selected = rng.choice(
    np.flatnonzero(eligible),
    size=50,
    replace=False
)

r, c = np.unravel_index(
    selected, valid.shape
)

x, y = rasterio.transform.xy(
    transform, r, c
)

project = Transformer.from_crs(
    crs, "EPSG:25833", always_xy=True
)

xe, ye = project.transform(x, y)

df = pd.DataFrame({
    "ID": np.arange(1, 51),
    "row": r,
    "col": c,
    "Easting": x,
    "Northing": y,
    "Manual_class": "",
    "Notes": ""
})

csv_path = folder / "validation_points.csv"

if not csv_path.exists():
    df.to_csv(csv_path, index=False)

url = "https://gdi.berlin.de/services/wms/dop_2021"

for i in range(50):

    path = folder / f"point_{i+1:02d}.png"

    if path.exists():
        continue

    cx, cy = xe[i], ye[i]

    bbox = [
        cx-30, cy-30,
        cx+30, cy+30
    ]

    params = {
        "SERVICE": "WMS",
        "VERSION": "1.3.0",
        "REQUEST": "GetMap",
        "LAYERS": "dop_2021_rgb",
        "STYLES": "",
        "CRS": "EPSG:25833",
        "BBOX": ",".join(map(str, bbox)),
        "WIDTH": 300,
        "HEIGHT": 300,
        "FORMAT": "image/png"
    }

    response = requests.get(
        url, params=params, timeout=90
    )

    response.raise_for_status()

    image = Image.open(
        BytesIO(response.content)
    ).convert("RGB")

    image.save(path)

    print(
        f"Orthophoto {i+1}/50 saved",
        flush=True
    )

# Create five visual interpretation sheets

for page in range(5):

    fig, axes = plt.subplots(
        2, 5, figsize=(16, 7)
    )

    for j, ax in enumerate(axes.flat):

        number = page * 10 + j + 1

        image = Image.open(
            folder / f"point_{number:02d}.png"
        )

        ax.imshow(
            image,
            extent=[-30, 30, -30, 30]
        )

        ax.add_patch(Rectangle(
            (-5, -5), 10, 10,
            fill=False,
            edgecolor="white",
            linewidth=2
        ))

        ax.set_title(f"Point {number:02d}")
        ax.axis("off")

    fig.suptitle(
        "Berlin | Independent Validation\n"
        "Classify the central 10 m square"
    )

    fig.text(
        0.5, 0.02,
        "Source: Geoportal Berlin / DOP20RGBI 2021",
        ha="center"
    )

    plt.savefig(
        folder / f"validation_sheet_{page+1}.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

print("\nValidation images prepared successfully.")
