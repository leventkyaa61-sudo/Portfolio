import numpy as np
import pandas as pd
import rasterio

rng = np.random.default_rng(42)

classes = {
    10: "Tree cover",
    30: "Grassland",
    40: "Cropland",
    50: "Built-up",
    80: "Water"
}

with rasterio.open(
    "data/processed/berlin_worldcover.tif"
) as src:
    labels = src.read(1)
    height, width = labels.shape
    transform = src.transform

with rasterio.open(
    "data/processed/berlin_multispectral.tif"
) as src:
    valid = src.read_masks(1) > 0

# Spatial blocks: 200 pixels = 2 km

block_size = 200
buffer = 10

rows = np.arange(height)
cols = np.arange(width)

ncols = (width + block_size - 1) // block_size

groups = (
    (rows[:, None] // block_size) * ncols
    + (cols[None, :] // block_size)
)

# Exclude 100 m along each block edge

interior = (
    (rows[:, None] % block_size >= buffer)
    & (rows[:, None] % block_size < block_size-buffer)
    & (cols[None, :] % block_size >= buffer)
    & (cols[None, :] % block_size < block_size-buffer)
)

eligible = (
    valid
    & interior
    & np.isin(labels, list(classes))
)

block_ids = np.unique(groups[eligible])

print("Available blocks:", len(block_ids))

# Allocate separate spatial blocks

for attempt in range(30):

    shuffled = rng.permutation(block_ids)
    n_test = int(len(shuffled) * 0.25)

    test_blocks = shuffled[:n_test]
    train_blocks = shuffled[n_test:]

    train_mask = eligible & np.isin(
        groups, train_blocks
    )

    test_mask = eligible & np.isin(
        groups, test_blocks
    )

    sufficient = all(
        np.sum(train_mask & (labels == code)) >= 3000
        and np.sum(test_mask & (labels == code)) >= 1500
        for code in classes
    )

    if sufficient:
        break

else:
    raise ValueError("Insufficient spatial samples")

samples = []

for code, name in classes.items():

    for split, mask, count in [
        ("train", train_mask, 3000),
        ("test", test_mask, 1500)
    ]:

        candidates = np.flatnonzero(
            mask & (labels == code)
        )

        selected = rng.choice(
            candidates,
            size=count,
            replace=False
        )

        r, c = np.unravel_index(
            selected, labels.shape
        )

        df = pd.DataFrame({
            "row": r,
            "col": c,
            "block": groups[r, c],
            "class": code,
            "class_name": name,
            "split": split
        })

        samples.append(df)

        print(name, split, count)

df = pd.concat(samples, ignore_index=True)

r = df["row"].to_numpy()
c = df["col"].to_numpy()

# Extract Sentinel-2 bands

with rasterio.open(
    "data/processed/berlin_multispectral.tif"
) as src:

    for i, name in enumerate(
        ["Blue", "Green", "Red", "NIR", "SWIR"], 1
    ):
        band = src.read(i)
        df[name] = band[r, c] / 10000.0

# Extract spectral indices

for name in ["NDVI", "NDWI", "NDBI"]:

    with rasterio.open(
        f"data/processed/berlin_{name.lower()}.tif"
    ) as src:
        band = src.read(1, masked=True)
        values = band[r, c]

        if np.any(np.ma.getmaskarray(values)):
            raise ValueError("Invalid sample found")

        df[name] = np.asarray(values)

# Pixel center coordinates

df["Easting"] = transform.c + (c + 0.5) * transform.a
df["Northing"] = transform.f + (r + 0.5) * transform.e

train = df[df["split"] == "train"]
test = df[df["split"] == "test"]

overlap = set(train["block"]) & set(test["block"])

assert len(overlap) == 0

train.to_csv("outputs/training_samples.csv", index=False)
test.to_csv("outputs/test_samples.csv", index=False)

print("\nTraining samples:", len(train))
print("Testing samples:", len(test))
print("Overlapping blocks:", len(overlap))

print("\nSpatial sampling completed successfully.")
