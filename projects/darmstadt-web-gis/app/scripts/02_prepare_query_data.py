import json
import numpy as np
import rasterio
from pathlib import Path

source = Path.home() / "Desktop/Darmstadt_Change_Detection/data"
output = Path("data/query")

years = [2019, 2023, 2025]
periods = [(2019, 2023), (2023, 2025), (2019, 2025)]

names = []

for index in ["ndvi", "ndbi"]:
    for year in years:
        names.append(f"{index}_{year}")

    for start, end in periods:
        names.append(f"delta_{index}_{start}_{end}")

reference = None
manifest = None

for name in names:

    with rasterio.open(source / f"{name}.tif") as src:

        grid = (src.crs, src.transform, src.shape)

        if src.crs.to_epsg() != 32632:
            raise ValueError("Unexpected CRS")

        if reference is None:
            reference = grid
            t = src.transform

            if t.b != 0 or t.d != 0 or t.a <= 0 or t.e >= 0:
                raise ValueError("Unexpected grid orientation")

            manifest = {
                "crs": "EPSG:32632",
                "width": src.width,
                "height": src.height,
                "left": t.c,
                "top": t.f,
                "pixel_width": t.a,
                "pixel_height": abs(t.e),
                "dtype": "float32",
                "byte_order": "little",
                "layers": {}
            }

        elif grid != reference:
            raise ValueError(f"Grid mismatch: {name}")

        arr = src.read(1, masked=True).filled(np.nan)
        arr = np.asarray(arr, dtype="<f4")

        file = output / f"{name}.bin"
        arr.tofile(file)

        assert file.stat().st_size == arr.size * 4

        manifest["layers"][name] = f"data/query/{name}.bin"

        print(
            "READY:", name,
            "| Valid pixels:", np.isfinite(arr).sum()
        )

(output / "grid.json").write_text(
    json.dumps(manifest, indent=2)
)

print("\nTotal query layers:", len(names))
print("PIXEL QUERY DATA READY")
