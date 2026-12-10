import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt

years = [2019, 2023, 2025]
indices = ["ndvi", "ndbi"]
thresholds = [0.05, 0.10, 0.15]

data = {}

for index in indices:
    for year in years:
        with rasterio.open(
            f"data/{index}_{year}.tif"
        ) as src:
            data[index, year] = src.read(1)
            pixel_area = abs(
                src.transform.a * src.transform.e
            ) / 1e6

common = np.logical_and.reduce([
    np.isfinite(arr) for arr in data.values()
])

total = int(common.sum())

if total == 0:
    raise ValueError("No common valid pixels.")

print("Common pixels:", total)
print("Common area (km2):",
      round(total * pixel_area, 3))

annual = []

for index in indices:
    for year in years:

        values = data[index, year][common]

        annual.append({
            "index": index.upper(),
            "year": year,
            "mean": np.mean(values),
            "median": np.median(values),
            "std": np.std(values),
            "p05": np.percentile(values, 5),
            "p95": np.percentile(values, 95)
        })

annual = pd.DataFrame(annual)

annual.to_csv(
    "results/common_pixel_statistics.csv",
    index=False
)

sensitivity = []

for index in indices:

    delta = (
        data[index, 2025][common]
        - data[index, 2019][common]
    )

    for t in thresholds:

        decrease = np.sum(delta < -t)
        increase = np.sum(delta > t)
        stable = np.sum(np.abs(delta) <= t)

        sensitivity.append({
            "index": index.upper(),
            "threshold": t,
            "decrease_km2": decrease * pixel_area,
            "stable_km2": stable * pixel_area,
            "increase_km2": increase * pixel_area,
            "decrease_pct": decrease / total * 100,
            "stable_pct": stable / total * 100,
            "increase_pct": increase / total * 100
        })

sensitivity = pd.DataFrame(sensitivity)

sensitivity.to_csv(
    "results/sensitivity_analysis.csv",
    index=False
)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

colors = {
    "NDVI": "#01665e",
    "NDBI": "#2166ac"
}

for ax, index in zip(axes, ["NDVI", "NDBI"]):

    sub = annual[annual["index"] == index]

    ax.plot(
        sub["year"], sub["mean"],
        marker="o",
        linewidth=2.5,
        markersize=8,
        color=colors[index]
    )

    for x, y in zip(sub["year"], sub["mean"]):
        ax.annotate(
            f"{y:.4f}", (x, y),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center"
        )

    ax.set_title(f"Mean {index}")
    ax.set_xticks(years)
    ax.set_ylabel("Index value")
    ax.set_ylim(-1, 1)
    ax.grid(alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)

fig.suptitle(
    "Darmstadt | Spectral Index Trends (2019-2025)",
    fontsize=17
)

fig.tight_layout()

fig.savefig(
    "maps/annual_index_trends.png",
    dpi=300, bbox_inches="tight"
)

plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(12, 6))

for ax, index in zip(axes, ["NDVI", "NDBI"]):

    sub = sensitivity[sensitivity["index"] == index]

    x = np.arange(len(sub))
    dec = sub["decrease_pct"].to_numpy()
    sta = sub["stable_pct"].to_numpy()
    inc = sub["increase_pct"].to_numpy()

    ax.bar(
        x, dec,
        color="#b35806",
        label="Decrease"
    )

    ax.bar(
        x, sta, bottom=dec,
        color="#d1d5db",
        label="Within threshold"
    )

    ax.bar(
        x, inc, bottom=dec+sta,
        color="#01665e",
        label="Increase"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(["0.05", "0.10", "0.15"])
    ax.set_xlabel("Change threshold (+/-)")
    ax.set_ylabel("Common study area (%)")
    ax.set_ylim(0, 100)
    ax.set_title(index)
    ax.spines[["top", "right"]].set_visible(False)

fig.suptitle(
    "Sensitivity Analysis | 2019-2025",
    fontsize=17
)

handles, labels = axes[0].get_legend_handles_labels()

fig.legend(
    handles, labels,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.015),
    ncol=3,
    frameon=False,
    fontsize=11,
    columnspacing=2.5
)

fig.tight_layout(rect=[0, 0.09, 1, 0.94])

fig.savefig(
    "maps/sensitivity_analysis.png",
    dpi=300, bbox_inches="tight"
)

plt.close(fig)

print("\nANNUAL INDEX STATISTICS")
print(annual.round(4).to_string(index=False))

print("\nSENSITIVITY ANALYSIS")
print(sensitivity.round(4).to_string(index=False))

print("\nSTATISTICAL ANALYSIS COMPLETED")
