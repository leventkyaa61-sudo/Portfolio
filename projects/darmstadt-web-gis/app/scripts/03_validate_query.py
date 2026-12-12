import json
import numpy as np
import rasterio
from pathlib import Path

source = Path.home() / "Desktop/Darmstadt_Change_Detection/data"

grid = json.loads(
    Path("data/query/grid.json").read_text()
)

results = {}
arrays = {}

for name, path in grid["layers"].items():

    with rasterio.open(source / f"{name}.tif") as src:
        original = src.read(1, masked=True).filled(np.nan)
        assert src.crs.to_epsg() == 32632
        assert src.shape == (grid["height"], grid["width"])

    exported = np.fromfile(
        path, dtype="<f4"
    ).reshape(grid["height"], grid["width"])

    np.testing.assert_array_equal(original, exported)

    arrays[name] = exported

    results[name] = {
        "valid_pixels": int(np.isfinite(exported).sum()),
        "exact_match": True
    }

    print("PASS:", name)

print("\nSELECTED PIXEL VERIFICATION")
print("Row: 298 | Column: 331")

for year in [2019, 2023, 2025]:

    ndvi = arrays[f"ndvi_{year}"][298, 331]
    ndbi = arrays[f"ndbi_{year}"][298, 331]

    print(year,
          "| NDVI:", round(float(ndvi), 4),
          "| NDBI:", round(float(ndbi), 4))

for index in ["ndvi", "ndbi"]:

    for start, end in [
        (2019, 2023), (2023, 2025), (2019, 2025)
    ]:

        delta = arrays[f"delta_{index}_{start}_{end}"]
        valid = np.isfinite(delta)

        expected = (
            arrays[f"{index}_{end}"]
            - arrays[f"{index}_{start}"]
        )

        assert valid.sum() == 303210

        np.testing.assert_allclose(
            delta[valid],
            expected[valid],
            atol=1e-7,
            rtol=0
        )

        print("CHANGE VERIFIED:",
              index, start, end)

Path("reports/validation_results.json").write_text(
    json.dumps(results, indent=2)
)

print("\nALL RASTER VALIDATION TESTS PASSED")
