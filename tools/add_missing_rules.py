import json

def create_missing_rules():
    rules = []
    
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    
    # 1. KB_STHIRA_
    # Condition could be just checking the planet for its Sthira karaka role
    sthira_map = {
        "Sun": "Father, Soul",
        "Moon": "Mother, Mind",
        "Mars": "Younger Siblings, Courage, Property",
        "Mercury": "Maternal Uncle, Speech, Intellect",
        "Jupiter": "Children, Wealth, Guru, Husband",
        "Venus": "Wife, Romance, Vehicles, Luxuries",
        "Saturn": "Elder Siblings, Longevity, Sorrows, Servants"
    }
    for p, meaning in sthira_map.items():
        rules.append({
            "rule_id": f"KB_STHIRA_{p.upper()}",
            "source": "BPHS",
            "condition": {"type": "planet_present", "planet": p},
            "ta": f"ஸ்திர காரகனாக {p}, {meaning} என்பதை குறிக்கிறது.",
            "en": f"As the Sthira Karaka for {meaning}, {p}'s placement reveals enduring fixed patterns in these areas of your life."
        })
        
    # 2. KB_KARMIC_
    # Rahu in houses 1-12
    for h in range(1, 13):
        rules.append({
            "rule_id": f"KB_KARMIC_RAHU_{h}",
            "source": "BPHS",
            "condition": {"type": "planet_in_house", "planet": "Rahu", "house": h},
            "ta": f"ராகு {h}ம் வீட்டில் இருப்பதால் கர்ம வினை தாக்கங்கள் உள்ளன.",
            "en": f"With Rahu in the {h} house, your karmic axis focuses heavily on themes of this house. Remedies involve conscious awareness of obsessions in this area and balancing them with the opposite house (Ketu)."
        })
        
    # 3. KB_LIFE_
    # We will trigger life rules by matching period scores
    for score in ["GREEN", "AMBER", "RED"]:
        rules.append({
            "rule_id": f"KB_LIFE_{score}",
            "source": "TimingModel",
            "condition": {"type": "always_true"}, # We'll just fetch these manually if needed, or by logic
            "ta": f"இந்த காலம் {score} நிறத்தால் குறிக்கப்பட்டுள்ளது.",
            "en": f"The overall life forecast is categorized as {score}, indicating the specific timing influences of the current planetary period."
        })
        
    # Open rules.json
    with open("backend/kb/rules.json", "r") as f:
        data = json.load(f)
        
    data.extend(rules)
    
    with open("backend/kb/rules.json", "w") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    create_missing_rules()
