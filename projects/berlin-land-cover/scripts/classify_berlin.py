import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt
import joblib

from contextlib import ExitStack
from rasterio.windows import Window
from rasterio.plot import plotting_extent
from rasterio.enums import Resampling
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

features = [
    "Blue", "Green", "Red", "NIR", "SWIR",
    "NDVI", "NDWI", "NDBI"
]

classes = {
    10: ("Tree cover", "#006400"),
    30: ("Grassland", "#ffff4c"),
    40: ("Cropland", "#f096ff"),
    50: ("Built-up", "#fa0000"),
    80: ("Water", "#0064c8")
}

model = joblib.load("outputs/svm_model.joblib")

output = "data/processed/berlin_svm.tif"

counts = {code: 0 for code in classes}

with ExitStack() as stack:

    src = stack.enter_context(rasterio.open(
        "data/processed/berlin_multispectral.tif"
    ))

    indices = [
        stack.enter_context(rasterio.open(
            f"data/processed/berlin_{name}.tif"
        ))
        for name in ["ndvi", "ndwi", "ndbi"]
    ]

    for ds in indices:
        assert ds.shape == src.shape
        assert ds.crs == src.crs
        assert ds.transform == src.transform

    profile = src.profile.copy()

    profile.update(
        count=1,
        dtype="uint8",
        nodata=0,
        compress="deflate"
    )

    dst = stack.enter_context(
        rasterio.open(output, "w", **profile)
    )

    dst.set_band_description(1, "SVM Land Cover")

    for row in range(0, src.height, 128):

        h = min(128, src.height - row)
        window = Window(0, row, src.width, h)

        bands = src.read(window=window)
        valid = np.all(bands > 0, axis=0)

        spectral = [
            ds.read(1, window=window)
            for ds in indices
        ]

        for arr in spectral:
            valid &= np.isfinite(arr)
            valid &= arr != -9999

        cube = np.concatenate([
            bands.astype(np.float64) / 10000.0,
            np.stack(spectral)
        ], axis=0)

        X = cube[:, valid].T

        result = np.zeros(
            valid.shape, dtype=np.uint8
        )

        predictions = []

        for start in range(0, len(X), 10000):

            batch = pd.DataFrame(
                X[start:start+10000],
                columns=features
            )

            predictions.append(model.predict(batch))

        if predictions:
            result[valid] = np.concatenate(predictions)

        for code in classes:
            counts[code] += int(
                np.sum(result == code)
            )

        dst.write(result, 1, window=window)

        progress = (row + h) / src.height * 100

        print(
            f"Classification progress: {progress:.1f}%",
            flush=True
        )

total = sum(counts.values())

if total == 0:
    raise ValueError("No classified pixels")

rows = []

for code, (name, color) in classes.items():

    rows.append({
        "Code": code,
        "Class": name,
        "Pixels": counts[code],
        "Area_km2": counts[code] * 0.0001,
        "Percent_of_classified_area":
            counts[code] / total * 100
    })

df = pd.DataFrame(rows)

df.to_csv(
    "outputs/svm_landcover_statistics.csv",
    index=False
)

print("\nLand Cover Statistics:")
print(df.round(3).to_string(index=False))
print("Total classified pixels:", total)

# Create classification map

with rasterio.open(output) as src:

    labels = src.read(
        1,
        out_shape=(
            max(1, src.height // 2),
            max(1, src.width // 2)
        ),
        resampling=Resampling.nearest
    )

    extent = plotting_extent(src)
    crs = src.crs

berlin = gpd.read_file(
    "data/raw/berlin_boundary.geojson"
).to_crs(crs)

display = np.zeros(labels.shape, dtype=np.uint8)

colors = ["white"]
legend = []

for i, (code, (name, color)) in enumerate(
    classes.items(), 1
):
    display[labels == code] = i
    colors.append(color)
    legend.append(Patch(facecolor=color, label=name))

legend.append(
    Patch(
        facecolor="white",
        edgecolor="gray",
        label="No data"
    )
)

fig, ax = plt.subplots(figsize=(13, 10))

ax.imshow(
    display,
    cmap=ListedColormap(colors),
    vmin=0,
    vmax=5,
    extent=extent,
    interpolation="nearest"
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
    "Berlin | SVM Land Cover Classification\n"
    "Sentinel-2 | 17 June 2021"
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.set_aspect("equal")

plt.savefig(
    "maps/berlin_svm_classification.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nBerlin classification completed successfully.")
