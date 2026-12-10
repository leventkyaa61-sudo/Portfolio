import json
import numpy as np
import rasterio

for year in [2019, 2023, 2025]:

    with open(f"data/metadata_{year}.json") as f:
        meta = json.load(f)

    props = meta["properties"]

    print(f"\n===== {year} =====")
    print("Processing baseline:",
          props.get("s2:processing_baseline"))
    print("BOA offset applied:",
          props.get("earthsearch:boa_offset_applied"))
    print("Available assets:", list(meta["assets"]))

    with rasterio.open(f"data/sentinel_{year}.tif") as src:

        for i, name in enumerate(src.descriptions, 1):

            arr = src.read(i)
            values = arr[np.isfinite(arr)]

            print(
                name,
                "| P1:", round(np.percentile(values, 1), 4),
                "| Median:", round(np.median(values), 4),
                "| P99:", round(np.percentile(values, 99), 4),
                "| Negative %:",
                round(np.mean(values < 0)*100, 2)
            )

print("\nRadiometric check completed.")
