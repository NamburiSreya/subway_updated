import pandas as pd
import os

os.makedirs("data/clean", exist_ok=True)

ingredients = [
    "Italian Bread",
    "Wheat Bread",
    "Flatbread",
    "Turkey",
    "Chicken",
    "Ham",
    "Roast Beef",
    "Bacon",
    "Cheddar Cheese",
    "American Cheese",
    "Provolone Cheese",
    "Lettuce",
    "Tomato",
    "Onion",
    "Spinach",
    "Pickles",
    "Olives",
    "Mayonnaise",
    "Mustard",
    "Chipotle Sauce",
    "BBQ Sauce",
    "Ranch Sauce",
    "Oil",
    "Vinegar",
    "Salt",
    "Pepper"
]

df = pd.DataFrame({
    "ingredient_id": [f"ING-{i+1:03d}" for i in range(len(ingredients))],
    "ingredient_name": ingredients,
    "unit": "unit"
})

df.to_csv("data/clean/ingredients.csv", index=False)

print("✅ Created data/clean/ingredients.csv")
print(df.head())
