import os
import random
import pandas as pd

random.seed(7)
os.makedirs("data/clean", exist_ok=True)

items = pd.read_csv("data/clean/menu_items.csv")
ings = pd.read_csv("data/clean/ingredients.csv")

# --- Categorize ingredients by name keywords ---
def categorize(name: str) -> str:
    n = name.lower()

    breads = ["bread", "flatbread", "wrap", "gluten free", "mini"]
    proteins = ["chicken", "steak", "turkey", "ham", "tuna", "bacon", "pepperoni",
                "salami", "roast beef", "meatballs", "egg", "patty"]
    cheeses = ["cheese", "feta", "swiss", "mozzarella", "provolone", "cheddar", "pepper jack"]
    veggies = ["lettuce", "tomato", "onion", "pepper", "cucumber", "spinach", "olives",
               "pickles", "jalapenos", "banana peppers", "avocado", "guacamole", "mushrooms", "corn"]
    sauces = ["sauce", "dressing", "mayo", "mayonnaise", "mustard", "aioli", "sriracha", "pesto",
              "oil", "vinegar"]
    seasonings = ["salt", "pepper", "oregano", "parmesan", "chili", "garlic powder"]
    extras = ["croutons", "bread crumbs", "seeds", "butter", "margarine", "relish", "hot sauce", "lemon", "lime"]

    if any(k in n for k in breads):
        return "bread"
    if any(k in n for k in proteins):
        return "protein"
    if any(k in n for k in cheeses):
        return "cheese"
    if any(k in n for k in veggies):
        return "veggie"
    if any(k in n for k in sauces):
        return "sauce"
    if any(k in n for k in seasonings):
        return "seasoning"
    if any(k in n for k in extras):
        return "extra"
    return "other"

ings["category"] = ings["ingredient_name"].astype(str).apply(categorize)

def pick(df: pd.DataFrame, k: int) -> pd.DataFrame:
    if len(df) == 0:
        return df
    k = min(k, len(df))
    return df.sample(k, replace=False)

# Category pools
pool = {c: ings[ings["category"] == c].copy() for c in ings["category"].unique()}

# If a category is missing, keep it empty (script still runs)
bread_pool = pool.get("bread", pd.DataFrame(columns=ings.columns))
protein_pool = pool.get("protein", pd.DataFrame(columns=ings.columns))
cheese_pool = pool.get("cheese", pd.DataFrame(columns=ings.columns))
veggie_pool = pool.get("veggie", pd.DataFrame(columns=ings.columns))
sauce_pool = pool.get("sauce", pd.DataFrame(columns=ings.columns))
season_pool = pool.get("seasoning", pd.DataFrame(columns=ings.columns))
extra_pool = pool.get("extra", pd.DataFrame(columns=ings.columns))

rows = []

for _, it in items.iterrows():
    item_id = it["item_id"]
    item_name = str(it.get("item_name", "")).lower()

    # --- Bread: always 1 ---
    chosen = []
    chosen.append(pick(bread_pool, 1))

    # --- Protein: always at least 1; sometimes 2 (double meat) ---
    protein_count = 1
    if random.random() < 0.20:  # 20% items have double protein
        protein_count = 2
    chosen.append(pick(protein_pool, protein_count))

    # --- Cheese: 70% chance of 1 ---
    if random.random() < 0.70:
        chosen.append(pick(cheese_pool, 1))

    # --- Veggies: 2–6 ---
    chosen.append(pick(veggie_pool, random.randint(2, 6)))

    # --- Sauces: 0–2 ---
    if random.random() < 0.85:  # most have sauce
        chosen.append(pick(sauce_pool, random.randint(1, 2)))

    # --- Seasonings: 0–2 ---
    if random.random() < 0.50:
        chosen.append(pick(season_pool, random.randint(1, 2)))

    # --- Extras: 0–1 ---
    if random.random() < 0.25:
        chosen.append(pick(extra_pool, 1))

    chosen_df = pd.concat([c for c in chosen if len(c) > 0], ignore_index=True).drop_duplicates("ingredient_id")

    # Quantity logic by category
    for _, ing in chosen_df.iterrows():
        cat = ing["category"]
        if cat == "bread":
            qty = 1
            unit = "unit"
        elif cat == "protein":
            qty = round(random.uniform(2.5, 6.0), 2)
            unit = "oz"
        elif cat == "cheese":
            qty = random.choice([1, 2])
            unit = "slice"
        elif cat == "veggie":
            qty = round(random.uniform(0.2, 1.0), 2)
            unit = "oz"
        elif cat == "sauce":
            qty = round(random.uniform(0.2, 1.2), 2)
            unit = "oz"
        elif cat in ["seasoning", "extra"]:
            qty = round(random.uniform(0.1, 0.5), 2)
            unit = "unit"
        else:
            qty = round(random.uniform(0.5, 2.0), 2)
            unit = "unit"

        rows.append({
            "item_id": item_id,
            "ingredient_id": ing["ingredient_id"],
            "qty_per_item": qty,
            "unit": unit
        })

bom = pd.DataFrame(rows)
bom.to_csv("data/clean/item_ingredients.csv", index=False)

print("✅ Saved data/clean/item_ingredients.csv")
print("Rows:", len(bom))
print(bom.head(15).to_string(index=False))

# Quick sanity stats: avg ingredients per item
avg_cnt = bom.groupby("item_id")["ingredient_id"].count().mean()
print(f"📌 Avg ingredients per item: {avg_cnt:.2f}")
