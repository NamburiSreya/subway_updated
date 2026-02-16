import os
from dotenv import load_dotenv
load_dotenv()
from exa_py import Exa

exa = Exa(os.getenv("EXA_API_KEY"))

queries = [
    "Subway US nutrition pdf site:subway.com filetype:pdf",
    "Subway US ingredients pdf site:subway.com filetype:pdf"
]

for q in queries:
    print("\nQUERY:", q)
    res = exa.search(q, num_results=5)
    for r in res.results:
        print("-", r.title)
        print(" ", r.url)
