# Subway Texas Pilot Dataset & Analysis

This project builds a **pilot dataset** for Subway store analysis in Texas.

## Scope
- One state: **Texas**
- Five cities
- Around **10 Subway locations**
- Menu extracted from official nutrition PDF
- Ingredients, sales, and supply generated synthetically for pilot/demo

---

## What this project contains

### Data (data/clean/)
- locations.csv → Texas Subway store list
- menu_items.csv → extracted menu items
- menu_items_clean.csv → cleaned menu list for reporting
- ingredients.csv → ingredient master list (synthetic)
- item_ingredients.csv → item-to-ingredient mapping
- sales_daily.csv → 60 days of synthetic store sales
- deliveries_weekly.csv → synthetic ingredient deliveries

### Scripts (src/)
- 00_test_exa.py → test Exa API connection
- 01_locations.py → collect Texas Subway locations
- 03_download_pdfs.py → download Subway nutrition PDF
- 04_extract_menu.py → extract menu items from PDF
- 05_generate_ingredients.py → generate ingredient list
- 06_make_bom.py → create item-ingredient mapping
- 07_synthetic_sales_supply.py → generate sales & deliveries
- 08_quick_analysis.py → analytics report
- 09_clean_menu_items.py → clean menu items
- 10_quick_analysis_clean.py → analytics using cleaned menu

---

## Setup Instructions

### 1. Create virtual environment
python -m venv .venv

### 2. Activate environment
Windows PowerShell:
..venv\Scripts\Activate.ps1

### 3. Install dependencies
pip install exa-py python-dotenv pandas pdfplumber
### 4. Add Exa API key
Create a `.env` file:

EXA_API_KEY=your_api_key_here


---

## Run Pipeline

python src/00_test_exa.py
python src/01_locations.py
python src/03_download_pdfs.py
python src/04_extract_menu.py
python src/05_generate_ingredients.py
python src/06_make_bom.py
python src/07_synthetic_sales_supply.py
## Run Analysis

python src/08_quick_analysis.py


Optional (cleaned menu version):
python src/09_clean_menu_items.py
python src/10_quick_analysis_clean.py


---

## Notes
- Ingredient list, BOM, sales, and deliveries are synthetic for pilot/demo use.
