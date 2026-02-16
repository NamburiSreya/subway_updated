import os
import pandas as pd

DATA_DIR = "data/clean"

FILES = {
    "locations": os.path.join(DATA_DIR, "locations.csv"),
    "menu": os.path.join(DATA_DIR, "menu_items.csv"),
    "ingredients": os.path.join(DATA_DIR, "ingredients.csv"),
    "bom": os.path.join(DATA_DIR, "item_ingredients.csv"),
    "sales": os.path.join(DATA_DIR, "sales_daily.csv"),
}

def must_read_csv(path: str) -> pd.DataFrame:
    """Read CSV or raise a friendly error."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)

def main():
    # What this does: loads your pilot datasets into pandas DataFrames
    locs = must_read_csv(FILES["locations"])
    menu = must_read_csv(FILES["menu"])
    ings = must_read_csv(FILES["ingredients"])
    bom = must_read_csv(FILES["bom"])
    sales = must_read_csv(FILES["sales"])

    # What this does: ensures date is treated as a date type (for daily/weekly stats)
    sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
    if sales["date"].isna().any():
        print("⚠️ Some rows have invalid dates. They will be ignored in date-based analysis.")
        sales = sales.dropna(subset=["date"])

    print("\n==============================")
    print("✅ PILOT QUICK ANALYSIS REPORT")
    print("==============================\n")

    # ---------------------------------------------------------------------
    # 1) TOP-SELLING ITEMS
    # What this does: totals qty_sold by item_id, joins item_name, prints Top N
    # ---------------------------------------------------------------------
    TOP_N_ITEMS = 15
    top_items = (
        sales.groupby("item_id", as_index=False)["qty_sold"].sum()
        .merge(menu[["item_id", "item_name"]], on="item_id", how="left")
        .sort_values("qty_sold", ascending=False)
        .head(TOP_N_ITEMS)
    )

    print(f"1) Top {TOP_N_ITEMS} selling items (overall)")
    print(top_items.to_string(index=False))
    print()

    # Optional: top items per store (Top 5 per location)
    TOP_PER_STORE = 5
    top_items_store = (
        sales.groupby(["location_id", "item_id"], as_index=False)["qty_sold"].sum()
        .merge(menu[["item_id", "item_name"]], on="item_id", how="left")
        .sort_values(["location_id", "qty_sold"], ascending=[True, False])
        .groupby("location_id")
        .head(TOP_PER_STORE)
    )
    print(f"1b) Top {TOP_PER_STORE} items per store")
    print(top_items_store.to_string(index=False))
    print()

    # ---------------------------------------------------------------------
    # 2) MOST-USED INGREDIENTS (based on BOM × sales)
    # What this does:
    # - joins sales with BOM by item_id to get ingredient + qty_per_item
    # - computes ingredient_units_used = qty_sold * qty_per_item
    # - totals by ingredient and prints Top N
    # ---------------------------------------------------------------------
    TOP_N_ING = 15
    sales_bom = sales.merge(bom, on="item_id", how="left")

    # If BOM missing for some items, those rows will have NaNs
    missing_bom = sales_bom["ingredient_id"].isna().sum()
    if missing_bom > 0:
        print(f"⚠️ {missing_bom} sales rows had no BOM match (missing ingredient mapping). They will be ignored for ingredient usage.")

    sales_bom = sales_bom.dropna(subset=["ingredient_id", "qty_per_item"]).copy()
    sales_bom["ingredient_units_used"] = sales_bom["qty_sold"] * sales_bom["qty_per_item"]

    top_ingredients = (
        sales_bom.groupby("ingredient_id", as_index=False)["ingredient_units_used"].sum()
        .merge(ings[["ingredient_id", "ingredient_name"]], on="ingredient_id", how="left")
        .sort_values("ingredient_units_used", ascending=False)
        .head(TOP_N_ING)
    )

    print(f"2) Top {TOP_N_ING} most-used ingredients (overall, from BOM × sales)")
    print(top_ingredients.to_string(index=False))
    print()

    # Optional: ingredient usage per store (Top 5 ingredients per location)
    TOP_ING_PER_STORE = 5
    top_ing_store = (
        sales_bom.groupby(["location_id", "ingredient_id"], as_index=False)["ingredient_units_used"].sum()
        .merge(ings[["ingredient_id", "ingredient_name"]], on="ingredient_id", how="left")
        .sort_values(["location_id", "ingredient_units_used"], ascending=[True, False])
        .groupby("location_id")
        .head(TOP_ING_PER_STORE)
    )
    print(f"2b) Top {TOP_ING_PER_STORE} ingredients per store")
    print(top_ing_store.to_string(index=False))
    print()

    # ---------------------------------------------------------------------
    # 3) STORE DEMAND COMPARISON
    # What this does:
    # - totals sales per location
    # - computes average daily units sold per location
    # - finds each store's busiest day
    # ---------------------------------------------------------------------
    # Total sales per store
    store_totals = (
        sales.groupby("location_id", as_index=False)["qty_sold"].sum()
        .rename(columns={"qty_sold": "total_units_sold"})
    )

    # Average per day per store
    store_daily = (
        sales.groupby(["location_id", "date"], as_index=False)["qty_sold"].sum()
        .rename(columns={"qty_sold": "daily_units_sold"})
    )
    store_avg_daily = (
        store_daily.groupby("location_id", as_index=False)["daily_units_sold"].mean()
        .rename(columns={"daily_units_sold": "avg_units_sold_per_day"})
    )

    # Busiest day per store
    busiest_day = (
        store_daily.sort_values(["location_id", "daily_units_sold"], ascending=[True, False])
        .groupby("location_id")
        .head(1)
        .rename(columns={"date": "busiest_date", "daily_units_sold": "busiest_day_units"})
    )
    busiest_day["busiest_date"] = busiest_day["busiest_date"].dt.date.astype(str)

    # Combine + attach city (for easier reading)
    store_summary = (
        store_totals.merge(store_avg_daily, on="location_id", how="left")
        .merge(busiest_day[["location_id", "busiest_date", "busiest_day_units"]], on="location_id", how="left")
        .merge(locs[["location_id", "city"]], on="location_id", how="left")
        .sort_values("total_units_sold", ascending=False)
    )

    # Round avg
    store_summary["avg_units_sold_per_day"] = store_summary["avg_units_sold_per_day"].round(2)

    print("3) Store demand comparison (ranked by total units sold)")
    print(store_summary.to_string(index=False))
    print()

    # Optional: City-level totals
    city_summary = (
        store_summary.groupby("city", as_index=False)["total_units_sold"].sum()
        .sort_values("total_units_sold", ascending=False)
    )
    print("3b) City-level demand (sum of store totals)")
    print(city_summary.to_string(index=False))
    print()

    print("✅ Done.\n")

if __name__ == "__main__":
    main()
