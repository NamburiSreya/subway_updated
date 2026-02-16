import pandas as pd
import numpy as np
from datetime import date, timedelta
import os

np.random.seed(7)
os.makedirs("data/clean", exist_ok=True)

locs = pd.read_csv("data/clean/locations.csv")
items = pd.read_csv("data/clean/menu_items.csv")
bom = pd.read_csv("data/clean/item_ingredients.csv")

# ---- SALES (daily) ----
DAYS = 60
start = date.today() - timedelta(days=DAYS)

sales_rows = []
for d in range(DAYS):
    day = start + timedelta(days=d)
    weekday = day.weekday()  # 0=Mon

    for _, loc in locs.iterrows():
        loc_id = loc["location_id"]

        # base demand varies per location
        base = np.random.randint(40, 100)

        # weekend bump
        if weekday in [5, 6]:
            base = int(base * 1.15)

        # pick 20 items per day sold in that store
        chosen = items.sample(min(20, len(items)), replace=False)

        for _, it in chosen.iterrows():
            qty = max(0, int(np.random.poisson(lam=base / len(chosen))))
            if qty > 0:
                sales_rows.append({
                    "date": str(day),
                    "location_id": loc_id,
                    "item_id": it["item_id"],
                    "qty_sold": qty
                })

sales = pd.DataFrame(sales_rows)
sales.to_csv("data/clean/sales_daily.csv", index=False)
print("✅ Saved data/clean/sales_daily.csv rows:", len(sales))

# ---- DELIVERIES (weekly) ----
sales_bom = sales.merge(bom, on="item_id", how="left")
sales_bom["qty_used"] = sales_bom["qty_sold"] * sales_bom["qty_per_item"]

sales_bom["date"] = pd.to_datetime(sales_bom["date"])
sales_bom["week_start"] = (sales_bom["date"] - pd.to_timedelta(sales_bom["date"].dt.weekday, unit="D")).dt.date.astype(str)

weekly_use = (sales_bom
              .groupby(["week_start", "location_id", "ingredient_id"], as_index=False)["qty_used"]
              .sum())

# delivery = usage + 20% buffer
weekly_use["qty_delivered"] = (weekly_use["qty_used"] * 1.2).round(2)

deliveries = weekly_use[["week_start", "location_id", "ingredient_id", "qty_delivered"]]
deliveries.to_csv("data/clean/deliveries_weekly.csv", index=False)
print("✅ Saved data/clean/deliveries_weekly.csv rows:", len(deliveries))
