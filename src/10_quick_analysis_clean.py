import os
import pandas as pd

DATA_DIR = "data/clean"

locs = pd.read_csv(os.path.join(DATA_DIR, "locations.csv"))
menu = pd.read_csv(os.path.join(DATA_DIR, "menu_items_clean.csv"))   # ✅ CLEAN MENU
ings = pd.read_csv(os.path.join(DATA_DIR, "ingredients.csv"))
bom = pd.read_csv(os.path.join(DATA_DIR, "item_ingredients.csv"))
sales = pd.read_csv(os.path.join(DATA_DIR, "sales_daily.csv"))

sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
sales = sales.dropna(subset=["date"])

print("\n==============================")
print("✅ PILOT QUICK ANALYSIS (CLEAN MENU)")
print("==============================\n")

# Top items (only items that exist in clean menu)
sales_clean = sales.merge(menu[["item_id", "item_name"]], on="item_id", how="inner")

top_items = (sales_clean.groupby(["item_id", "item_name"], as_index=False)["qty_sold"]
             .sum()
             .sort_values("qty_sold", ascending=False)
             .head(15))

print("1) Top 15 selling items (cleaned)")
print(top_items.to_string(index=False))
print()

# Store comparison (same as before)
store_summary = (sales.groupby("location_id", as_index=False)["qty_sold"].sum()
                 .rename(columns={"qty_sold": "total_units_sold"})
                 .merge(locs[["location_id", "city"]], on="location_id", how="left")
                 .sort_values("total_units_sold", ascending=False))

print("2) Store demand comparison")
print(store_summary.to_string(index=False))
print("\n✅ Done.\n")
