import json
from backend.engine.models import PlanetName

with open("backend/kb/rules.json", "r") as f:
    rules = json.load(f)

rule_ids = {r["rule_id"] for r in rules}

missing = []
for p in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN, PlanetName.RAHU, PlanetName.KETU]:
    for h in range(1, 13):
        for suffix in ["MEANING", "TIMING", "PRACTICE"]:
            rid = f"KB_PLANET_IN_HOUSE_{p.name}_{h}_{suffix}"
            if rid not in rule_ids:
                missing.append(rid)

print(f"Total missing rules: {len(missing)}")
if missing:
    print(f"First 10 missing: {missing[:10]}")
