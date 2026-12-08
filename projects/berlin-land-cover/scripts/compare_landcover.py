import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt

with rasterio.open(
    "data/processed/berlin_svm.tif"
) as src:
    svm = src.read(1)
    transform = src.transform
    crs = src.crs

with rasterio.open(
    "data/processed/berlin_worldcover.tif"
) as src:
    esa = src.read(1)

    assert src.transform == transform
    assert src.crs == crs
    assert esa.shape == svm.shape

classes = {
    10: "Tree cover",
    30: "Grassland",
    40: "Cropland",
    50: "Built-up",
    80: "Water"
}

valid = (
    np.isin(svm, list(classes))
    & np.isin(esa, list(classes))
)

if not valid.any():
    raise ValueError("No common valid pixels")

rows = []

for code, name in classes.items():

    esa_area = np.sum(
        (esa == code) & valid
    ) * 0.0001

    svm_area = np.sum(
        (svm == code) & valid
    ) * 0.0001

    rows.append({
        "Class": name,
        "WorldCover_km2": esa_area,
        "SVM_km2": svm_area,
        "Difference_km2": svm_area - esa_area
    })

df = pd.DataFrame(rows)

df.to_csv(
    "outputs/landcover_comparison.csv",
    index=False
)

print(df.round(3).to_string(index=False))

agreement = np.mean(svm[valid] == esa[valid])

print("\nCompared pixels:", valid.sum())
print(f"Map agreement: {agreement:.2%}")

pd.DataFrame([{
    "Compared_pixels": int(valid.sum()),
    "Map_agreement": agreement
}]).to_csv(
    "outputs/map_agreement.csv",
    index=False
)

fig, ax = plt.subplots(figsize=(11, 7))

df.plot(
    x="Class",
    y=["WorldCover_km2", "SVM_km2"],
    kind="bar",
    color=["#64748b", "#168aad"],
    ax=ax
)

ax.set_title("Berlin | Land Cover Area Comparison")
ax.set_ylabel("Area (km2)")
ax.set_xlabel("Land Cover Class")
ax.tick_params(axis="x", rotation=15)
ax.legend(["ESA WorldCover", "SVM"])
ax.grid(axis="y", alpha=0.2)

plt.tight_layout()

plt.savefig(
    "maps/landcover_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nComparison completed successfully.")
