import json
with open("backend/kb/rules.json", "r") as f:
    rules = json.load(f)

en_texts = [r.get("en", "") for r in rules]
unique_en = set(en_texts)

print(f"Total rules: {len(rules)}")
print(f"Unique English texts: {len(unique_en)}")

ta_texts = [r.get("ta", "") for r in rules]
unique_ta = set(ta_texts)
print(f"Unique Tamil texts: {len(unique_ta)}")
