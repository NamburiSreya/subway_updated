import os
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

from exa_py import Exa

api_key = os.getenv("EXA_API_KEY")
exa = Exa(api_key)

STATE = "TX"
CITIES = ["Houston", "Dallas", "Austin", "San Antonio", "Fort Worth"]
PER_CITY = 2

rows = []

for city in CITIES:
    print(f"\nSearching stores in {city}...")

    # search for official Subway restaurant pages for the city
    query = f"site:restaurants.subway.com {city} TX Subway"
    res = exa.search(query, num_results=10)

    count = 0
    for r in res.results:
        url = r.url.lower()

        # only keep actual store pages (they contain /tx/ or city path)
        if "restaurants.subway.com" in url:
            count += 1
            rows.append({
                "location_id": f"{STATE}-{city[:3].upper()}-{count}",
                "city": city,
                "state": STATE,
                "store_url": r.url,
                "source_title": r.title
            })

        if count >= PER_CITY:
            break

df = pd.DataFrame(rows)
df.to_csv("data/clean/locations.csv", index=False)

print("\n✅ Saved data/clean/locations.csv")
print(df)
print("\nRow count:", len(df))
