import pandas as pd
import random
import os

random.seed(7)
os.makedirs("data/clean", exist_ok=True)

items = pd.read_csv("data/clean/menu_items.csv")
ings = pd.read_csv("data/clean/ingredients.csv")

rows = []

for _, it in items.iterrows():
    item_id = it["item_id"]

    # each item gets 6–10 ingredients (synthetic but realistic for pilot)
    chosen = ings.sample(random.randint(6, 10), replace=False)

    for _, ing in chosen.iterrows():
        rows.append({
            "item_id": item_id,
            "ingredient_id": ing["ingredient_id"],
            "qty_per_item": round(random.uniform(1, 5), 2),
            "unit": ing.get("unit", "unit")
        })

bom = pd.DataFrame(rows)
bom.to_csv("data/clean/item_ingredients.csv", index=False)

print("✅ Saved data/clean/item_ingredients.csv")
print("Rows:", len(bom))
print(bom.head(10))
