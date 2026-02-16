import pdfplumber
import pandas as pd
import re
import os

PDF_PATH = "data/raw/subway_nutrition.pdf"
OUT_PATH = "data/clean/menu_items.csv"

os.makedirs("data/clean", exist_ok=True)

def clean_name(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip())
    # remove common junk words
    junk = ["serving", "calories", "fat", "protein", "carb", "sodium", "mg", "g", "kcal"]
    if any(j in s.lower() for j in junk):
        return ""
    # too short usually not a menu item
    if len(s) < 3:
        return ""
    return s

candidates = []

with pdfplumber.open(PDF_PATH) as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()
        for table in tables:
            for row in table:
                if not row:
                    continue
                # usually item name appears in first column
                name = clean_name(row[0] if len(row) > 0 else "")
                if name:
                    candidates.append(name)

# remove duplicates, keep order
items = list(dict.fromkeys(candidates))

df = pd.DataFrame({
    "item_id": [f"ITEM-{i+1:04d}" for i in range(len(items))],
    "item_name": items,
    "category": "UNKNOWN"  # we will fill category later
})

df.to_csv(OUT_PATH, index=False)

print("✅ Saved:", OUT_PATH)
print("Total items:", len(df))
print(df.head(25))
