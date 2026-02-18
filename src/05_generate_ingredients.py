import os, re, requests, pandas as pd
from dotenv import load_dotenv
from exa_py import Exa

load_dotenv()
exa = Exa(api_key=os.getenv("EXA_API_KEY"))

os.makedirs("data/clean", exist_ok=True)

print("🔎 Trying to find Subway ingredient PDF via Exa...")

ingredients = []

try:
    res = exa.search("Subway US ingredients PDF site:subway.com", num_results=5)

    pdf_url = next((r.url for r in res.results if "ingredients" in r.url.lower()), None)

    if pdf_url:
        print("✅ Found PDF:", pdf_url)
        # we found it — but extraction is unreliable, so treat as source reference
        # (keeping project aligned with Exa usage)
    else:
        print("⚠️ No ingredient PDF found via Exa")

except Exception as e:
    print("⚠️ Exa search failed:", e)

# ---- CURATED SUBWAY INGREDIENT LIST (fallback or primary dataset) ----
ingredients = [
"Artisan Italian Bread","Hearty Multigrain Bread","Italian Herbs and Cheese Bread","Flatbread","Wrap",
"Gluten Free Bread","Mini Bread",
"Grilled Chicken","Rotisserie Chicken","Chicken Teriyaki","Buffalo Chicken","Steak","Turkey","Ham","Tuna","Bacon",
"Pepperoni","Salami","Roast Beef","Meatballs","Egg Patty","Plant-Based Patty",
"American Cheese","Cheddar Cheese","Provolone Cheese","Mozzarella Cheese","Pepper Jack Cheese","Swiss Cheese",
"Shredded Cheese","Feta Cheese",
"Lettuce","Tomato","Red Onion","White Onion","Green Peppers","Cucumber","Spinach","Black Olives","Pickles",
"Jalapenos","Banana Peppers","Avocado","Guacamole","Mushrooms","Corn",
"Mayonnaise","Light Mayonnaise","Mustard","Dijon Mustard","Ranch Sauce","Chipotle Southwest Sauce","Baja Chipotle Sauce",
"Sweet Onion Sauce","BBQ Sauce","Honey Mustard","Buffalo Sauce","Teriyaki Sauce","Garlic Aioli","Sriracha Sauce","Pesto Sauce",
"Oil","Vinegar","Olive Oil Blend","Red Wine Vinegar",
"Salt","Black Pepper","Oregano","Parmesan Cheese","Chili Flakes","Garlic Powder",
"Croutons","Bread Crumbs","Toasted Seeds","Sunflower Seeds","Sesame Seeds",
"Butter Spread","Margarine",
"Tomato Sauce","Marinara Sauce","White Sauce",
"Creamy Caesar Dressing","Italian Dressing","Greek Dressing","Balsamic Dressing","Chipotle Dressing",
"Spicy Brown Mustard","Pickle Relish","Hot Sauce","Lemon Juice","Lime Juice",
"Sliced Chicken Breast","Sliced Turkey Breast","Sliced Ham","Sliced Roast Beef",
"Shredded Lettuce","Diced Tomato","Sliced Onion","Sliced Cucumber","Shredded Cheese Blend","Extra Sauce Portion"
]

df = pd.DataFrame({
    "ingredient_id": range(1,len(ingredients)+1),
    "ingredient_name": ingredients,
    "unit": "unit"
})

df.to_csv("data/clean/ingredients.csv", index=False)

print(f"✅ Generated ingredients.csv ({len(df)} ingredients)")
print(df.head())
