import json
from collections import Counter

with open("backend/kb/rules.json", "r") as f:
    rules = json.load(f)

prefixes = [r.get("en", "")[:50] for r in rules]
counts = Counter(prefixes)
common = counts.most_common(10)
print("Most common English sentence prefixes:")
for p, c in common:
    print(f"  [{c} times]: {p}...")
