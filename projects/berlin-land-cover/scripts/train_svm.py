import pandas as pd
import matplotlib.pyplot as plt
import joblib
import time

from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    cohen_kappa_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)

features = [
    "Blue", "Green", "Red", "NIR", "SWIR",
    "NDVI", "NDWI", "NDBI"
]

classes = [10, 30, 40, 50, 80]

names = [
    "Tree cover",
    "Grassland",
    "Cropland",
    "Built-up",
    "Water"
]

train = pd.read_csv("outputs/training_samples.csv")
test = pd.read_csv("outputs/test_samples.csv")

X_train = train[features]
y_train = train["class"]

X_test = test[features]
y_test = test["class"]

model = Pipeline([
    ("scaler", StandardScaler()),
    ("svm", SVC(
        kernel="rbf",
        C=10,
        gamma="scale",
        cache_size=512
    ))
])

print("Training SVM...", flush=True)

start = time.perf_counter()
model.fit(X_train, y_train)
elapsed = time.perf_counter() - start

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
kappa = cohen_kappa_score(y_test, predictions)
f1 = f1_score(y_test, predictions, average="macro")

print("\nSVM Results")
print(f"Accuracy: {accuracy:.4f}")
print(f"Cohen's Kappa: {kappa:.4f}")
print(f"Macro F1: {f1:.4f}")
print(f"Training time: {elapsed:.2f} seconds")

report = classification_report(
    y_test,
    predictions,
    labels=classes,
    target_names=names,
    output_dict=True,
    zero_division=0
)

report_df = pd.DataFrame(report).T

print(report_df.round(4).to_string())

report_df.to_csv(
    "outputs/svm_classification_report.csv"
)

pd.DataFrame([{
    "Model": "SVM",
    "Accuracy": accuracy,
    "Kappa": kappa,
    "Macro_F1": f1,
    "Training_seconds": elapsed
}]).to_csv(
    "outputs/svm_metrics.csv",
    index=False
)

joblib.dump(
    model,
    "outputs/svm_model.joblib"
)

cm = confusion_matrix(
    y_test, predictions, labels=classes
)

pd.DataFrame(
    cm, index=names, columns=names
).to_csv("outputs/svm_confusion_matrix.csv")

fig, ax = plt.subplots(figsize=(9, 8))

ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=names
).plot(
    ax=ax,
    cmap="Blues",
    xticks_rotation=30
)

ax.set_title("SVM | Confusion Matrix")

plt.savefig(
    "maps/svm_confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nSVM completed successfully.")
