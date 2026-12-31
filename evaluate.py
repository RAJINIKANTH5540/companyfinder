"""How often does a messy spelling find the right company? Run: python evaluate.py"""
import random
from search import load, search, words

def typo(w):
    if len(w) < 4: return w
    i = random.randrange(1, len(w) - 1)
    return w[:i] + w[i + 1:]

STYLES = {
    "suffix dropped": lambda w: " ".join(w),
    "Pvt. Ltd.": lambda w: " ".join(w) + " Pvt. Ltd.",
    "no spaces": lambda w: "".join(w),
    "word order": lambda w: " ".join(w[::-1]),
    "cut-short words": lambda w: " ".join(x[:5] for x in w),
    "typo per word": lambda w: " ".join(typo(x) for x in w),
    "sound spelling": lambda w: " ".join(w).replace("ee", "i").replace("y", "i").replace("v", "w").replace("th", "t"),
    "(I) and &": lambda w: " ".join(w).replace("india", "(I)") + " & Co",
}

def run():
    random.seed(1)
    companies = load()
    for style, make in STYLES.items():
        hits = 0
        for c in companies:
            found = search(companies, make(list(words(c["name"]))))[0]
            hits += c["name"] in list(dict.fromkeys(r["name"] for r in found))[:5]
        print(f"{style:16} {hits / len(companies):.1%}")

if __name__ == "__main__":
    run()
