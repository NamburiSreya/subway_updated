import os
from dotenv import load_dotenv
load_dotenv()
from exa_py import Exa

exa = Exa(os.getenv("EXA_API_KEY"))

queries = [
    "site:subway.com us nutrition en filetype:pdf",
    "site:subway.com us ingredients en filetype:pdf",
]

for q in queries:
    print("\nQUERY:", q)
    res = exa.search(q, num_results=10)
    for r in res.results:
        if r.url.lower().endswith(".pdf"):
            print("-", r.title)
            print(" ", r.url)
