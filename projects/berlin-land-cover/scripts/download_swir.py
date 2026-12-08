from pystac_client import Client
import planetary_computer
import requests
from pathlib import Path
import json
import time

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

collection = catalog.get_collection("sentinel-2-l2a")

out_dir = Path("data/raw/sentinel_20210617")
metadata_path = out_dir / "metadata.json"
metadata = json.loads(metadata_path.read_text())

for info in metadata:

    out_file = out_dir / info["id"] / "swir.tif"
    temp_file = out_file.with_suffix(".part")

    if out_file.exists() and out_file.stat().st_size > 0:
        print("Already downloaded:", info["id"])

    else:
        for attempt in range(1, 4):
            try:
                item = collection.get_item(info["id"])
                signed = planetary_computer.sign(item)

                print("Downloading:", info["id"], flush=True)

                with requests.get(
                    signed.assets["B11"].href,
                    stream=True,
                    timeout=(30, 300)
                ) as response:

                    response.raise_for_status()

                    with open(temp_file, "wb") as f:
                        for chunk in response.iter_content(
                            chunk_size=1048576
                        ):
                            if chunk:
                                f.write(chunk)

                temp_file.replace(out_file)
                print("Saved successfully.")
                break

            except requests.RequestException as e:
                print("Connection error. Attempt:", attempt)

                if attempt == 3:
                    raise

                time.sleep(5)

    info["assets"]["B11"] = str(out_file)

    metadata_path.write_text(
        json.dumps(metadata, indent=2)
    )

print("All SWIR files completed successfully.")
