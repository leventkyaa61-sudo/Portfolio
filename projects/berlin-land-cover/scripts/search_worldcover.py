from pystac_client import Client

catalog = Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1"
)

search = catalog.search(
    collections=["esa-worldcover"],
    bbox=[13.08, 52.33, 13.77, 52.68],
    datetime="2021-01-01/2021-12-31"
)

items = list(search.items())

print("WorldCover tiles found:", len(items))

for item in items:
    print("ID:", item.id)
    print("Assets:", list(item.assets.keys()))

print("Search completed.")
