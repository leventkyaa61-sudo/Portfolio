from pystac_client import Client
import pandas as pd

catalog = Client.open(
    "https://earth-search.aws.element84.com/v1"
)

bbox = [8.55, 49.80, 8.77, 49.96]
years = [2019, 2023, 2025]
records = []

for year in years:
    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=bbox,
        datetime=f"{year}-06-01/{year}-08-31",
        query={"eo:cloud_cover": {"lt": 10}}
    )

    items = list(search.items())
    print(f"\nYEAR {year}: {len(items)} scenes found")

    for item in items:
        records.append({
            "year": year,
            "date": item.datetime.strftime("%Y-%m-%d"),
            "cloud_cover": item.properties["eo:cloud_cover"],
            "scene_id": item.id
        })

df = pd.DataFrame(records, columns=[
    "year", "date", "cloud_cover", "scene_id"
])

df = df.sort_values(["year", "cloud_cover"])
df.to_csv("results/sentinel_candidates.csv", index=False)

print("\nBEST CANDIDATES:")
print(df.groupby("year").head(5).to_string(index=False))
print("\nSearch completed.")
