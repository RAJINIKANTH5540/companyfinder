"""Company data and typo-tolerant search. No web code here."""
import csv, re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from rapidfuzz import fuzz

SUFFIXES = {"private", "pvt", "p", "limited", "ltd", "llp", "the", "and", "co", "company"}
ALIASES = {"i": "india", "ind": "india", "mfg": "manufacturing", "intl": "international",
           "trader": "trading", "traders": "trading"}
# spellings that sound alike in Indian names
SOUNDS = (("ph", "f"), ("w", "v"), ("ee", "i"), ("y", "i"), ("oo", "u"), ("th", "t"),
          ("dh", "d"), ("sh", "s"), ("ck", "k"), ("iia", "ia"))
MATCH, NEAR = 80, 55

@lru_cache(maxsize=4096)
def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return tuple(ALIASES.get(w, w) for w in found if w not in SUFFIXES) or tuple(found)

def load(path=Path(__file__).parent / "companies.csv"):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["number"] = r.pop("company_number")
        r["old_names"] = [n for n in r.pop("old_name").split("|") if n]
    shared = Counter(r["name"] for r in rows)
    for r in rows:
        r["same_name"] = shared[r["name"]]
    return rows

@lru_cache(maxsize=4096)
def sound(word):
    for old, new in SOUNDS:
        word = word.replace(old, new)
    return re.sub(r"(.)\1+", r"\1", word)  # double letters

def name_score(query, name):
    """Compare as typed, then by sound (ranked slightly lower)."""
    q, n = words(query), words(name)
    return max(compare(q, n), compare(tuple(map(sound, q)), tuple(map(sound, n))) - 2)

def compare(q, n):
    if not q or not n:
        return 0
    def word_score(a, b):
        return 95 if len(a) >= 2 and a != b and b.startswith(a) else fuzz.ratio(a, b)
    by_word = sum(max(word_score(a, b) for b in n) for a in q) / len(q)
    joined = fuzz.ratio("".join(q), "".join(n))  # missing or extra spaces
    return max(joined, 0.9 * by_word + 0.1 * joined)

def score(query, company):
    compact = re.sub(r"[^A-Z0-9]", "", query.upper())
    number = company["number"]
    if len(compact) >= 6 and any(ch.isdigit() for ch in compact):
        if compact == number:
            return 100, "Company number"
        if compact in number:
            return 95, "Part of company number"
        ratio = fuzz.ratio(compact, number)
        if len(compact) >= 18 and ratio >= 90:
            return ratio, "Similar company number, please check it"
    best = (name_score(query, company["name"]), "")
    for old in company["old_names"]:
        s = name_score(query, old)
        if s > best[0]:
            best = (s, f"Old name: {old}")
    return best

def search(companies, query="", state="", status=""):
    """Return (results, matches hidden by filters, near misses)."""
    scored = []
    for c in companies:
        s, why = score(query, c) if query else (100, "")
        scored.append((s, {**c, "matched": why}))
    scored.sort(key=lambda p: (-p[0], p[1]["name"], p[1]["number"]))
    passes = lambda c: state in ("", c["state"]) and status in ("", c["status"])
    matches = [c for s, c in scored if s >= MATCH]
    results = [c for c in matches if passes(c)]
    near = [] if results else [c for s, c in scored if NEAR <= s < MATCH and passes(c)][:3]
    return results, len(matches) - len(results), near
