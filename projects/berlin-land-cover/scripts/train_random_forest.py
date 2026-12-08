import pandas as pd
import matplotlib.pyplot as plt
import joblib
import time

from sklearn.ensemble import RandomForestClassifier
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

model = RandomForestClassifier(
    n_estimators=300,
    max_features="sqrt",
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

print("Training Random Forest...", flush=True)

start = time.perf_counter()

model.fit(X_train, y_train)

elapsed = time.perf_counter() - start

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
kappa = cohen_kappa_score(y_test, predictions)
f1 = f1_score(y_test, predictions, average="macro")

print("\nRandom Forest Results")
print(f"Accuracy: {accuracy:.4f}")
print(f"Cohen's Kappa: {kappa:.4f}")
print(f"Macro F1: {f1:.4f}")
print(f"Training time: {elapsed:.2f} seconds")

report = classification_report(
    y_test,
    predictions,
    labels=classes,
    target_names=names,
    zero_division=0,
    output_dict=True
)

report_df = pd.DataFrame(report).T

print("\nClassification Report:")
print(report_df.round(4).to_string())

report_df.to_csv(
    "outputs/rf_classification_report.csv"
)

pd.DataFrame([{
    "Model": "Random Forest",
    "Accuracy": accuracy,
    "Kappa": kappa,
    "Macro_F1": f1,
    "Training_seconds": elapsed
}]).to_csv(
    "outputs/rf_metrics.csv",
    index=False
)

# Save trained model

joblib.dump(
    model,
    "outputs/random_forest_model.joblib"
)

# Confusion matrix

cm = confusion_matrix(
    y_test, predictions, labels=classes
)

pd.DataFrame(
    cm, index=names, columns=names
).to_csv("outputs/rf_confusion_matrix.csv")

fig, ax = plt.subplots(figsize=(9, 8))

ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=names
).plot(
    ax=ax,
    cmap="Blues",
    xticks_rotation=30
)

ax.set_title("Random Forest | Confusion Matrix")

plt.savefig(
    "maps/rf_confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Feature importance

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
}).sort_values(
    "Importance", ascending=False
)

importance.to_csv(
    "outputs/rf_feature_importance.csv",
    index=False
)

print("\nFeature Importance:")
print(importance.round(4).to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 6))

ax.barh(
    importance["Feature"],
    importance["Importance"],
    color="steelblue"
)

ax.invert_yaxis()
ax.set_xlabel("Importance")
ax.set_title("Random Forest | Feature Importance")

plt.tight_layout()

plt.savefig(
    "maps/rf_feature_importance.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nRandom Forest completed successfully.")
