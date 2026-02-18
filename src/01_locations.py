import os
import random
import re
import pandas as pd
from dotenv import load_dotenv
from exa_py import Exa

load_dotenv()

api_key = os.getenv("EXA_API_KEY")
exa = Exa(api_key)

# ---------- CONFIG ----------

STATE_CITIES = {
    "TX": ["Houston", "Dallas", "Austin", "San Antonio", "Fort Worth"],
    "CA": ["Los Angeles", "San Diego", "San Jose", "San Francisco", "Sacramento"],
    "FL": ["Miami", "Orlando", "Tampa", "Jacksonville", "Fort Lauderdale"],
}

PER_CITY = 3
NUM_RESULTS = 50   # increase for reliability

STORE_TYPES = ["downtown", "mall", "suburb", "highway", "campus"]

# ---------- ADDRESS PARSER ----------

def parse_address_from_title(title: str):
    """
    Extracts street, city, state from titles like:
    'Wraps & More | SUBWAY at 9569 S. Main Street Houston TX'
    """
    m = re.search(r"SUBWAY at\s+(.+?)\s+([A-Za-z .'-]+)\s+([A-Z]{2})\s*$", str(title))
    if not m:
        return "", "", ""
    street = m.group(1).strip()
    city = m.group(2).strip()
    state = m.group(3).strip()
    return street, city, state

# ---------- MAIN SEARCH ----------

rows = []
seen_urls = set()

for state, cities in STATE_CITIES.items():
    for city in cities:
        print(f"\nSearching stores in {city}, {state}...")

        query = f"site:restaurants.subway.com {city} {state} Subway"
        res = exa.search(query, num_results=NUM_RESULTS)

        count = 0
        for r in res.results:
            url = (r.url or "").strip()
            url_lower = url.lower()

            if "restaurants.subway.com" not in url_lower:
                continue
            if url_lower in seen_urls:
                continue

            seen_urls.add(url_lower)
            count += 1

            # Extract real address from title
            street, city_parsed, state_parsed = parse_address_from_title(r.title)

            rows.append({
                "location_id": f"{state}-{city[:3].upper()}-{count:02d}",
                "city": city_parsed if city_parsed else city,
                "state": state_parsed if state_parsed else state,
                "street_address": street,
                "store_url": url,
                "source_title": r.title,
                "store_type": random.choices(
                    STORE_TYPES,
                    weights=[0.25, 0.20, 0.35, 0.15, 0.05],
                    k=1
                )[0]
            })

            if count >= PER_CITY:
                break

# ---------- SAVE ----------

df = pd.DataFrame(rows)

os.makedirs("data/clean", exist_ok=True)
df.to_csv("data/clean/locations.csv", index=False)

print("\n✅ Saved data/clean/locations.csv")
print(df.head(20))
print("\nRow count:", len(df))
