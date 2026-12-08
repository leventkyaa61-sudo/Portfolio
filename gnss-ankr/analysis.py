
import pandas as pd
import matplotlib.pyplot as plt

# Read GNSS data
df = pd.read_csv("data/ANKR.tenv3", sep=r"\s+")
df.columns = df.columns.str.lstrip("_")
df = df.sort_values("yyyy.yyyy").reset_index(drop=True)

# Calculate coordinates
df["East"] = df["e0(m)"] + df["east(m)"]
df["North"] = df["n0(m)"] + df["north(m)"]
df["Up"] = df["u0(m)"] + df["up(m)"]

# Convert displacement to millimeters
df["East_mm"] = (df["East"] - df["East"].iloc[0]) * 1000
df["North_mm"] = (df["North"] - df["North"].iloc[0]) * 1000
df["Up_mm"] = (df["Up"] - df["Up"].iloc[0]) * 1000

print(df[["yyyy.yyyy", "East_mm", "North_mm", "Up_mm"]].head())

# Create displacement graph
plt.figure(figsize=(12, 5))

plt.scatter(df["yyyy.yyyy"], df["East_mm"],
            s=3, color="royalblue")

plt.title("ANKR GNSS Station - East Displacement")
plt.xlabel("Year")
plt.ylabel("Displacement (mm)")
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("ANKR_East.png", dpi=300)
plt.close()


fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)

axes[0].scatter(df["yyyy.yyyy"], df["East_mm"],
                s=3, color="royalblue")
axes[0].set_ylabel("East (mm)")

axes[1].scatter(df["yyyy.yyyy"], df["North_mm"],
                s=3, color="green")
axes[1].set_ylabel("North (mm)")

axes[2].scatter(df["yyyy.yyyy"], df["Up_mm"],
                s=3, color="darkorange")
axes[2].set_ylabel("Up (mm)")
axes[2].set_xlabel("Year")

for ax in axes:
    ax.grid(True, alpha=0.3)

fig.suptitle("ANKR GNSS Station - ENU Time Series")

plt.tight_layout()
plt.savefig("ANKR_ENU.png", dpi=300)
plt.close()


from scipy.stats import linregress

east_fit = linregress(df["yyyy.yyyy"], df["East_mm"])
north_fit = linregress(df["yyyy.yyyy"], df["North_mm"])
up_fit = linregress(df["yyyy.yyyy"], df["Up_mm"])

print("\nEstimated Velocities:")
print(f"East:  {east_fit.slope:.3f} mm/year")
print(f"North: {north_fit.slope:.3f} mm/year")
print(f"Up:    {up_fit.slope:.3f} mm/year")


import math

ve = east_fit.slope
vn = north_fit.slope
vu = up_fit.slope

horizontal_velocity = math.sqrt(ve**2 + vn**2)
azimuth = math.degrees(math.atan2(ve, vn)) % 360

print("\nHorizontal Motion:")
print(f"Velocity: {horizontal_velocity:.3f} mm/year")
print(f"Azimuth: {azimuth:.3f} degrees")


# Data quality control

print("\nData Quality Report:")

print("Total records:", len(df))
print("First observation:", df["YYMMMDD"].iloc[0])
print("Last observation:", df["YYMMMDD"].iloc[-1])

print("Missing values:", df.isna().sum().sum())
print("Duplicate dates:", df["MJD"].duplicated().sum())

gaps = df["MJD"].diff()

print("Largest gap (days):", gaps.max())
print("Gaps longer than 30 days:", (gaps > 30).sum())


import numpy as np

print("\nOutlier Screening:")

for component in ["East_mm", "North_mm", "Up_mm"]:

    changes = df[component].diff()
    changes = changes[df["MJD"].diff() == 1]

    median = changes.median()
    mad = np.median(np.abs(changes - median))

    threshold = 6 * 1.4826 * mad

    flagged = np.abs(changes - median) > threshold

    print(f"{component}: {flagged.sum()} flagged changes")
    print(f"Threshold: {threshold:.3f} mm")


# Seasonal velocity model

t = df["yyyy.yyyy"].to_numpy()
t = t - t[0]

X = np.column_stack([
    np.ones(len(t)),
    t,
    np.sin(2 * np.pi * t),
    np.cos(2 * np.pi * t),
    np.sin(4 * np.pi * t),
    np.cos(4 * np.pi * t)
])

print("\nSeasonal Model Results:")

for component in ["East_mm", "North_mm", "Up_mm"]:

    y = df[component].to_numpy()

    beta = np.linalg.lstsq(X, y, rcond=None)[0]

    predicted = X @ beta
    residuals = y - predicted

    velocity = beta[1]

    amplitude = np.hypot(beta[2], beta[3])

    rmse = np.sqrt(np.mean(residuals**2))

    print(f"\n{component}")
    print(f"Velocity: {velocity:.3f} mm/year")
    print(f"Annual amplitude: {amplitude:.3f} mm")
    print(f"RMSE: {rmse:.3f} mm")


# Earthquake discontinuity model

dates = pd.to_datetime(df["MJD"],
                       unit="D", origin="1858-11-17")

step1 = (dates >= "1999-08-17").astype(float)
step2 = (dates >= "1999-11-12").astype(float)

X_step = np.column_stack([X, step1, step2])

print("\nDiscontinuity Model Results:")

if np.linalg.matrix_rank(X_step) == X_step.shape[1]:

    for component in ["East_mm", "North_mm", "Up_mm"]:

        y = df[component].to_numpy()

        beta = np.linalg.lstsq(X_step, y, rcond=None)[0]

        residuals = y - X_step @ beta
        rmse = np.sqrt(np.mean(residuals**2))

        print(f"\n{component}")
        print(f"Velocity: {beta[1]:.3f} mm/year")
        print(f"Izmit offset: {beta[6]:.3f} mm")
        print(f"Duzce offset: {beta[7]:.3f} mm")
        print(f"RMSE: {rmse:.3f} mm")

else:
    print("Offsets cannot be estimated separately.")


# Residual-based outlier screening

print("\nResidual Quality Analysis:")

for component in ["East_mm", "North_mm", "Up_mm"]:

    y = df[component].to_numpy()

    beta = np.linalg.lstsq(X_step, y, rcond=None)[0]

    residuals = y - X_step @ beta

    median = np.median(residuals)

    mad = np.median(np.abs(residuals - median))

    sigma = 1.4826 * mad

    flagged = np.abs(residuals - median) > 4.5 * sigma

    print(f"\n{component}")
    print(f"Robust sigma: {sigma:.3f} mm")
    print(f"Flagged observations: {flagged.sum()}")
    print(f"Flagged ratio: {flagged.mean()*100:.2f}%")


# Filtered velocity model

print("\nFiltered Model Results:")

for component in ["East_mm", "North_mm", "Up_mm"]:

    y = df[component].to_numpy()

    beta = np.linalg.lstsq(X_step, y, rcond=None)[0]

    residuals = y - X_step @ beta

    median = np.median(residuals)
    mad = np.median(np.abs(residuals - median))

    sigma = 1.4826 * mad

    mask = np.abs(residuals - median) <= 4.5 * sigma

    beta_clean = np.linalg.lstsq(
        X_step[mask], y[mask], rcond=None
    )[0]

    residuals_clean = y[mask] - X_step[mask] @ beta_clean

    rmse = np.sqrt(np.mean(residuals_clean**2))

    print(f"\n{component}")
    print(f"Retained records: {mask.sum()}")
    print(f"Original velocity: {beta[1]:.3f} mm/year")
    print(f"Filtered velocity: {beta_clean[1]:.3f} mm/year")
    print(f"Velocity difference: {beta_clean[1]-beta[1]:.3f}")
    print(f"Filtered RMSE: {rmse:.3f} mm")


# Model comparison

models = ["Linear", "Seasonal", "Offsets", "Filtered"]
components = ["East_mm", "North_mm", "Up_mm"]

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

results = []

for ax, component in zip(axes, components):

    y = df[component].to_numpy()

    b1 = np.linalg.lstsq(X[:, :2], y, rcond=None)[0]
    b2 = np.linalg.lstsq(X, y, rcond=None)[0]
    b3 = np.linalg.lstsq(X_step, y, rcond=None)[0]

    residuals = y - X_step @ b3
    med = np.median(residuals)
    sigma = 1.4826 * np.median(np.abs(residuals-med))

    mask = np.abs(residuals-med) <= 4.5*sigma

    b4 = np.linalg.lstsq(
        X_step[mask], y[mask], rcond=None
    )[0]

    velocities = [b1[1], b2[1], b3[1], b4[1]]

    bars = ax.bar(models, velocities,
                  color=["gray", "royalblue",
                         "orange", "seagreen"])

    ax.bar_label(bars, fmt="%.3f", padding=3)
    ax.set_title(component.replace("_mm", ""))
    ax.set_ylabel("Velocity (mm/year)")
    ax.tick_params(axis="x", rotation=30)
    ax.grid(axis="y", alpha=0.3)
    ax.margins(y=0.15)

    for model, velocity in zip(models, velocities):
        results.append([component, model, velocity])

fig.suptitle("ANKR - Velocity Model Comparison")

plt.tight_layout()
plt.savefig("ANKR_Model_Comparison.png", dpi=300)
plt.close()

pd.DataFrame(
    results,
    columns=["Component", "Model", "Velocity_mm_year"]
).to_csv("model_comparison.csv", index=False)

print("\nModel comparison files saved successfully.")


# Extended discontinuity model

# Read unique event dates from the downloaded ANKR subset.
event_rows = pd.read_csv("ANKR_Events.txt", sep=r"\s+", header=None,
                         usecols=[0, 1], names=["station", "event"])
event_dates = sorted({
    pd.to_datetime(value, format="%y%b%d").strftime("%Y-%m-%d")
    for value in event_rows.loc[event_rows["station"] == "ANKR", "event"]
})

steps = [
    (dates >= event).astype(float)
    for event in event_dates
]

X_full = np.column_stack([X] + steps)

# NGL MIDAS columns 9–11: velocities; 12–14: uncertainties, m/year.
midas_rows = [line.split() for line in open("ANKR_MIDAS.txt", encoding="utf-8")
              if line.split() and line.split()[0] == "ANKR"]
if len(midas_rows) != 1:
    raise ValueError("Expected exactly one ANKR MIDAS record")
reference = np.asarray(midas_rows[0][8:11], dtype=float) * 1000
reference_se = np.asarray(midas_rows[0][11:14], dtype=float) * 1000

print("\nExtended Model Results:")

if np.linalg.matrix_rank(X_full) == X_full.shape[1]:

    for component, ref in zip(
        ["East_mm", "North_mm", "Up_mm"],
        reference
    ):

        y = df[component].to_numpy()

        beta = np.linalg.lstsq(
            X_full, y, rcond=None
        )[0]

        residuals = y - X_full @ beta

        rmse = np.sqrt(np.mean(residuals**2))

        print(f"\n{component}")
        print(f"Velocity: {beta[1]:.3f} mm/year")
        print(f"MIDAS: {ref:.3f} mm/year")
        print(f"Difference: {beta[1]-ref:.3f}")
        print(f"RMSE: {rmse:.3f} mm")

else:
    print("Some offsets cannot be estimated separately.")


# Resolve dependent discontinuities

groups = {}

for event in event_dates:

    step = (dates >= event).astype(float)
    k = int((step == 0).sum())

    if 0 < k < len(df):
        groups.setdefault(k, []).append(event)

unique_steps = []

print("\nDiscontinuity Groups:")

for k, events in groups.items():

    step = (np.arange(len(df)) >= k).astype(float)
    unique_steps.append(step)

    print("Events:", ", ".join(events))

X_final = np.column_stack([X] + unique_steps)

rank = np.linalg.matrix_rank(X_final)

print("\nMatrix columns:", X_final.shape[1])
print("Matrix rank:", rank)

if rank == X_final.shape[1]:

    print("\nRevised Model Results:")

    for component, ref in zip(
        ["East_mm", "North_mm", "Up_mm"],
        reference
    ):

        y = df[component].to_numpy()

        beta = np.linalg.lstsq(
            X_final, y, rcond=None
        )[0]

        residuals = y - X_final @ beta
        rmse = np.sqrt(np.mean(residuals**2))

        print(f"\n{component}")
        print(f"Velocity: {beta[1]:.3f} mm/year")
        print(f"MIDAS difference: {beta[1]-ref:.3f}")
        print(f"RMSE: {rmse:.3f} mm")

else:
    print("Further rank analysis required.")


# Velocity uncertainty analysis

print("\nVelocity Uncertainty Analysis:")

A = np.linalg.pinv(X_final)

day = df["MJD"].to_numpy().astype(int)
day = day - day.min()

for component in ["East_mm", "North_mm", "Up_mm"]:

    y = df[component].to_numpy()

    beta = A @ y
    residuals = y - X_final @ beta

    n, p = X_final.shape

    variance = np.sum(residuals**2) / (n-p)

    se = np.sqrt(variance * np.sum(A[1]**2))

    q = np.zeros(day.max() + 1)
    q[day] = A[1] * residuals

    print(f"\n{component}")
    print(f"Velocity: {beta[1]:.3f} mm/year")
    print(f"OLS uncertainty: {se:.3f} mm/year")

    for L in [30, 90, 365]:

        var_hac = np.dot(q, q)

        for lag in range(1, L+1):

            weight = 1 - lag/(L+1)

            var_hac += 2 * weight * np.dot(
                q[lag:], q[:-lag]
            )

        hac_se = np.sqrt(max(var_hac, 0))

        print(f"HAC ({L} days): {hac_se:.3f} mm/year")


# Final model visualization

fig, axes = plt.subplots(3, 1, figsize=(14, 11),
                         sharex=True)

components = ["East_mm", "North_mm", "Up_mm"]

for ax, component in zip(axes, components):

    y = df[component].to_numpy()

    beta = np.linalg.lstsq(X_final, y, rcond=None)[0]

    predicted = X_final @ beta

    rmse = np.sqrt(np.mean((y-predicted)**2))

    ax.scatter(df["yyyy.yyyy"], y,
               s=3, color="gray", alpha=0.5,
               label="GNSS observations")

    ax.scatter(df["yyyy.yyyy"], predicted,
               s=3, color="crimson",
               label="Extended model")

    ax.set_title(
        f"{component} | Velocity: {beta[1]:.3f} mm/year"
        f" | RMSE: {rmse:.3f} mm"
    )

    ax.set_ylabel("Displacement (mm)")
    ax.legend()
    ax.grid(alpha=0.2)

axes[-1].set_xlabel("Year")

fig.suptitle("ANKR - GNSS Observations and Fitted Model")

plt.tight_layout()
plt.savefig("ANKR_Final_Model.png", dpi=300)
plt.close()

print("\nFinal model figure saved successfully.")


# Common-sample model evaluation

print("\nFinal RMSE Comparison:")

summary = []

for component in ["East_mm", "North_mm", "Up_mm"]:

    y = df[component].to_numpy()

    b3 = np.linalg.lstsq(X_step, y, rcond=None)[0]
    r = y - X_step @ b3

    med = np.median(r)
    sigma = 1.4826 * np.median(np.abs(r-med))
    mask = np.abs(r-med) <= 4.5*sigma

    b4 = np.linalg.lstsq(
        X_step[mask], y[mask], rcond=None
    )[0]

    predictions = [
        X[:, :2] @ np.linalg.lstsq(X[:, :2], y, rcond=None)[0],
        X @ np.linalg.lstsq(X, y, rcond=None)[0],
        X_step @ b3,
        X_step @ b4,
        X_final @ np.linalg.lstsq(X_final, y, rcond=None)[0]
    ]

    print(f"\n{component}")

    for i, pred in enumerate(predictions, 1):

        rmse = np.sqrt(np.mean((y-pred)**2))

        print(f"Model {i}: {rmse:.3f} mm")
        summary.append([component, i, rmse])

pd.DataFrame(
    summary,
    columns=["Component", "Model", "RMSE_mm"]
).to_csv("final_rmse_comparison.csv", index=False)


# Final model and reference comparison (all five models)
comparison = pd.read_csv("model_comparison.csv")
extra = []
for component, ref in zip(components, reference):
    y = df[component].to_numpy()
    b5 = np.linalg.lstsq(X_final, y, rcond=None)[0]
    extra.extend([[component, "Extended", b5[1]],
                  [component, "MIDAS", ref]])
comparison = pd.concat([comparison, pd.DataFrame(
    extra, columns=comparison.columns)], ignore_index=True)
comparison.to_csv("velocity_comparison_all.csv", index=False)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
for ax, component in zip(axes, components):
    sub = comparison[comparison["Component"] == component]
    bars = ax.bar(sub["Model"], sub["Velocity_mm_year"],
                  color=["gray", "royalblue", "orange",
                         "seagreen", "purple", "slategray"])
    ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=8)
    ax.set_title(component.replace("_mm", ""))
    ax.set_ylabel("Velocity (mm/year)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    ax.margins(y=0.2)
fig.suptitle("ANKR | Five velocity models and MIDAS (IGS20)")
fig.tight_layout()
fig.savefig("ANKR_All_Models.png", dpi=300)
plt.close(fig)
