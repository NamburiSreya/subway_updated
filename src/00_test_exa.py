import os
from dotenv import load_dotenv

load_dotenv()  # loads .env from current folder

from exa_py import Exa

api_key = os.getenv("EXA_API_KEY")
if not api_key:
    raise ValueError("EXA_API_KEY not found. Make sure it's in .env in the project root.")

exa = Exa(api_key)

res = exa.search(
    "Subway nutrition ingredient guide PDF site:subway.com",
    num_results=3,
    contents={"text": True},
)

print("Got results:", len(res.results))
for r in res.results:
    print("\n---")
    print("Title:", r.title)
    print("URL:", r.url)
    print("Text sample:", (r.text or "")[:200])
