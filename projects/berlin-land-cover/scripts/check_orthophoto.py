import requests
import xml.etree.ElementTree as ET

url = "https://gdi.berlin.de/services/wms/dop_2021"

response = requests.get(
    url,
    params={
        "service": "WMS",
        "request": "GetCapabilities",
        "version": "1.3.0"
    },
    timeout=120
)

response.raise_for_status()

root = ET.fromstring(response.content)

print("Available orthophoto layers:")

for layer in root.findall(".//{*}Layer"):

    name = layer.find("{*}Name")
    title = layer.find("{*}Title")

    if name is not None:
        print(
            "Layer:", name.text,
            "| Title:",
            title.text if title is not None else ""
        )

print("\nOrthophoto service connected successfully.")
