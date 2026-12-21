import json

EN_TO_TA = {
    "Sun": "சூரியன்",
    "Moon": "சந்திரன்",
    "Mars": "செவ்வாய்",
    "Mercury": "புதன்",
    "Jupiter": "குரு",
    "Venus": "சுக்கிரன்",
    "Saturn": "சனி",
    "Rahu": "ராகு",
    "Ketu": "கேது"
}

def fix_kb():
    with open("backend/kb/rules.json", "r", encoding="utf-8") as f:
        rules = json.load(f)
        
    for rule in rules:
        if "ta" in rule:
            text = rule["ta"]
            for en, ta in EN_TO_TA.items():
                # Replace "Sun-ன்" with "சூரியன்-ன்" etc.
                text = text.replace(f"{en}-", f"{ta}-")
                # Also handles "Sun "
                text = text.replace(f"{en} ", f"{ta} ")
                # Also handles " Sun"
                text = text.replace(f" {en}", f" {ta}")
                
            rule["ta"] = text
            
    with open("backend/kb/rules.json", "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fix_kb()
