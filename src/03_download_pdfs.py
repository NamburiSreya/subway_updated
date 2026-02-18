import os
import urllib.request

NUTRITION_URL = "https://www.subway.com/en-us/-/media/northamerica/usa/nutrition/nutritiondocuments/2025/us_nutrition_w4_eng_9-2025.pdf"
INGREDIENTS_URL = "https://www.subway.com/en-us/-/media/northamerica/usa/nutrition/nutritiondocuments/2025/us_ingredients_eng_1-23-25.pdf"

os.makedirs("data/raw", exist_ok=True)

def download(url: str, out_path: str):
    # Pretend to be a normal browser (some sites block Python default downloader)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept": "application/pdf,*/*"
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = resp.read()
    with open(out_path, "wb") as f:
        f.write(data)

    print(f"✅ Downloaded {out_path} ({len(data)/1024:.1f} KB)")

print("Downloading nutrition PDF...")
download(NUTRITION_URL, "data/raw/subway_nutrition.pdf")

print("Downloading ingredients PDF...")
download(INGREDIENTS_URL, "data/raw/subway_ingredients.pdf")
