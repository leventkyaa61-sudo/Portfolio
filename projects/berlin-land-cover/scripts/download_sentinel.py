from pystac_client import Client
import planetary_computer
import requests
from pathlib import Path
import json

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

bbox = [13.08, 52.33, 13.77, 52.68]

search = catalog.search(
    collections=["sentinel-2-l2a"],
    bbox=bbox,
    datetime="2021-06-17/2021-06-17",
    query={"eo:cloud_cover": {"lt": 10}}
)

items = list(search.items())
items.sort(key=lambda x: x.id)

print(f"Items found: {len(items)}")

out_dir = Path("data/raw/sentinel_20210617")
out_dir.mkdir(parents=True, exist_ok=True)

bands_to_download = {
    "B02": "blue",
    "B03": "green",
    "B04": "red",
    "B08": "nir",
    "SCL": "scl"
}

metadata = []

for item in items:
    signed_item = planetary_computer.sign_inplace(item)

    item_dir = out_dir / item.id
    item_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nDownloading item: {item.id}")

    item_info = {
        "id": item.id,
        "date": str(item.datetime.date()),
        "cloud_cover": item.properties.get("eo:cloud_cover"),
        "assets": {}
    }

    for asset_key, short_name in bands_to_download.items():
        asset = signed_item.assets[asset_key]
        url = asset.href
        out_file = item_dir / f"{short_name}.tif"

        print(f"  {asset_key} -> {out_file.name}")

        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out_file, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

        item_info["assets"][asset_key] = str(out_file)

    metadata.append(item_info)

with open(out_dir / "metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print("\nDownload completed successfully.")
