import json

with open("backend/kb/rules.json", "r", encoding="utf-8") as f:
    rules = json.load(f)

missing_ta = 0
for rule in rules:
    if "ta" not in rule or not rule["ta"]:
        missing_ta += 1

print(f"Total rules: {len(rules)}")
print(f"Rules missing Tamil: {missing_ta}")

prefixes = set()
for rule in rules:
    pid = "_".join(rule["rule_id"].split("_")[:2])
    prefixes.add(pid)

print(f"Prefixes: {sorted(list(prefixes))}")
