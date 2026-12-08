import json
import requests
import planetary_computer
import xml.etree.ElementTree as ET
from pathlib import Path
from pystac_client import Client

root = Path("data/raw/sentinel_20210617")

metadata = json.loads(
    (root / "metadata.json").read_text()
)

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

collection = catalog.get_collection("sentinel-2-l2a")

for info in metadata:
    item = collection.get_item(info["id"])
    signed = planetary_computer.sign(item)

    print("\nScene:", item.id)
    print("Processing baseline:",
          item.properties.get("s2:processing_baseline"))

    response = requests.get(
        signed.assets["product-metadata"].href,
        timeout=120
    )

    response.raise_for_status()
    xml = ET.fromstring(response.content)

    for element in xml.iter():
        tag = element.tag.split("}")[-1]

        if tag in [
            "PROCESSING_BASELINE",
            "BOA_QUANTIFICATION_VALUE",
            "BOA_ADD_OFFSET"
        ]:
            print(tag, element.attrib, element.text)

    path = root / item.id / "product_metadata.xml"
    path.write_bytes(response.content)

print("\nRadiometric check completed.")
