import numpy as np
import pandas as pd
import rasterio
import joblib

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    cohen_kappa_score,
    confusion_matrix
)

path = "outputs/validation/validation_points.csv"

df = pd.read_csv(path)

labels = [
    99,10,50,50,99,50,50,50,50,10,
    40,10,99,10,10,50,50,99,50,99,
    99,10,50,99,99,50,99,10,99,50,
    10,10,10,10,30,80,10,99,99,10,
    10,99,99,99,10,99,99,99,99,99
]

assert len(df) == 50

df["AI_proposed_class"] = df["ID"].map(
    dict(enumerate(labels, 1))
)

r = df["row"].to_numpy()
c = df["col"].to_numpy()

features = [
    "Blue", "Green", "Red", "NIR", "SWIR",
    "NDVI", "NDWI", "NDBI"
]

with rasterio.open(
    "data/processed/berlin_multispectral.tif"
) as src:

    for i, name in enumerate(features[:5], 1):
        df[name] = src.read(i)[r,c] / 10000.0

for name in features[5:]:

    with rasterio.open(
        f"data/processed/berlin_{name.lower()}.tif"
    ) as src:
        df[name] = src.read(1)[r,c]

classes = [10,30,40,50,80]

names = [
    "Tree cover", "Grassland",
    "Cropland", "Built-up", "Water"
]

valid = df["AI_proposed_class"].isin(classes)

assert np.isfinite(
    df.loc[valid, features].to_numpy()
).all()

assert (
    df.loc[valid, features] != -9999
).all().all()

results = []

for name, filename in [
    ("Random Forest", "random_forest_model.joblib"),
    ("SVM", "svm_model.joblib")
]:

    model = joblib.load("outputs/" + filename)

    prediction = model.predict(
        df.loc[valid, features]
    )

    truth = df.loc[valid, "AI_proposed_class"]

    accuracy = accuracy_score(truth, prediction)
    kappa = cohen_kappa_score(truth, prediction)

    df.loc[valid, name + "_prediction"] = prediction

    correct = int(np.sum(
        truth.to_numpy() == prediction
    ))

    results.append({
        "Model": name,
        "Evaluated_samples": len(truth),
        "Correct": correct,
        "Accuracy": accuracy,
        "Kappa": kappa
    })

    print("\nMODEL:", name)
    print("Correct:", correct, "/", len(truth))
    print(f"Pilot agreement: {accuracy:.2%}")
    print(f"Kappa: {kappa:.4f}")

    print(classification_report(
        truth, prediction,
        labels=classes,
        target_names=names,
        zero_division=0
    ))

    cm = confusion_matrix(
        truth, prediction, labels=classes
    )

    pd.DataFrame(
        cm, index=names, columns=names
    ).to_csv(
        "outputs/validation/"
        + name.replace(" ", "_")
        + "_confusion_matrix.csv"
    )

df.to_csv(
    "outputs/validation/validation_results.csv",
    index=False
)

summary = pd.DataFrame(results)

summary.to_csv(
    "outputs/validation/validation_metrics.csv",
    index=False
)

print("\nFINAL VALIDATION RESULTS")
print(summary.to_string(index=False))
print("\nExcluded samples:", int((~valid).sum()))
print("Pilot validation completed successfully.")
