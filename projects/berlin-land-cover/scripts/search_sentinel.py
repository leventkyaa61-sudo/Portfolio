from pystac_client import Client

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

# Berlin bounding box (WGS84)
bbox = [13.08, 52.33, 13.77, 52.68]

search = catalog.search(
    collections=["sentinel-2-l2a"],
    bbox=bbox,
    datetime="2021-06-01/2021-08-31",
    query={"eo:cloud_cover": {"lt": 10}}
)

items = list(search.items())
items.sort(key=lambda x: x.properties["eo:cloud_cover"])

print("Total images found:", len(items))

for item in items[:10]:
    print(
        item.id,
        item.datetime.date(),
        "Cloud cover:",
        item.properties["eo:cloud_cover"]
    )

