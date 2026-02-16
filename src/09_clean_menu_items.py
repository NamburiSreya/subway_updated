import pandas as pd
import re

IN_PATH = "data/clean/menu_items.csv"
OUT_PATH = "data/clean/menu_items_clean.csv"

df = pd.read_csv(IN_PATH)

# Words that indicate it's NOT a menu item (usually ingredients/condiments/headings)
block_keywords = [
    "u.s. nutrition", "nutrition information", "september", "page",
    "calories", "serving size", "footlong", "double values",
    "cheese amount", "pepper", "mustard", "mayonnaise", "vinegar", "oil",
    "provolone", "cheddar", "lettuce", "tomato", "onion", "pickles", "olives",
    "ranch", "bbq", "sriracha", "sauce"
]

def looks_like_real_menu_item(name: str) -> bool:
    if not isinstance(name, str):
        return False
    n = name.strip()
    if len(n) < 4:
        return False

    low = n.lower()

    # Remove headings/ingredient lines
    if any(k in low for k in block_keywords):
        return False

    # If it's only 1 word, it's often an ingredient (e.g., "Cheese")
    if len(n.split()) == 1:
        return False

    # Keep common menu patterns
    keep_patterns = [
        r"^6\"?\s",          # starts with 6"
        r"^12\"?\s",         # starts with 12"
        r"cookie", r"chips", r"hash browns", r"wrap", r"salad",
        r"sub", r"steak", r"turkey", r"chicken", r"ham", r"meatball",
        r"club", r"b\.m\.t", r"italian", r"philly"
    ]
    if any(re.search(p, low) for p in keep_patterns):
        return True

    # Otherwise allow multi-word names that look like a product (pilot rule)
    # (letters + spaces, not mostly punctuation)
    if re.search(r"[a-zA-Z]", n) and len(n.split()) >= 2:
        return True

    return False

df_clean = df[df["item_name"].apply(looks_like_real_menu_item)].copy()

# Keep original item_id so it still matches sales_daily.csv
df_clean = df_clean.reset_index(drop=True)

df_clean.to_csv(OUT_PATH, index=False)
print("✅ Saved:", OUT_PATH)
print("Original items:", len(df), " Clean items:", len(df_clean))
print(df_clean.head(25))
