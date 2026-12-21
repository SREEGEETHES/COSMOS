import json
import os

def generate_kb():
    rules = []
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    houses = list(range(1, 13))
    
    # 1. Planet in House (9 x 12 = 108)
    for p in planets:
        for h in houses:
            rules.append({
                "rule_id": f"KB_PLANET_IN_HOUSE_{p.upper()}_{h}",
                "source": "BPHS",
                "condition": {"type": "planet_in_house", "planet": p, "house": h},
                "en": f"The {p} in the {h} house influences this area of your life significantly, bringing its natural karakatvas to the forefront.",
                "ta": f"{h}-ம் வீட்டில் {p} இருப்பது உங்கள் வாழ்க்கையின் இந்தப் பகுதியை கணிசமாகப் பாதிக்கிறது, இது அதன் இயல்பான காரகத்துவங்களை முன்னிலைக்குக் கொண்டுவருகிறது."
            })
            
    # 2. Dasha Rules
    dignities = ["Exalted", "Own", "Friend", "Neutral", "Enemy", "Debilitated"]
    for p in planets:
        for d in dignities:
            rules.append({
                "rule_id": f"KB_DASHA_{p.upper()}_{d.upper()}",
                "source": "Phaladeepika",
                "condition": {"type": "dasha_period", "lord": p, "dignity": d},
                "en": f"During this {p} period, its {d} state will direct the major themes of your life.",
                "ta": f"இந்த {p} காலகட்டத்தில், அதன் {d} நிலை உங்கள் வாழ்க்கையின் முக்கிய கருப்பொருள்களை வழிநடத்தும்."
            })
            
    # 3. Functional Roles
    roles = ["Yogakaraka", "Maraka", "Badhaka", "Subha", "Papa"]
    for p in planets:
        for r in roles:
            rules.append({
                "rule_id": f"KB_ROLE_{p.upper()}_{r.upper()}",
                "source": "BPHS",
                "condition": {"type": "functional_role", "role": r, "planet": p},
                "en": f"{p} acts as a {r} for this chart, bringing specific life themes.",
                "ta": f"{p} இந்த ஜாதகத்திற்கு ஒரு {r}-ஆக செயல்படுகிறது, இது குறிப்பிட்ட வாழ்க்கைக் கருப்பொருள்களைக் கொண்டுவருகிறது."
            })
            
    # 4. Chara Karakas
    charas = ["Atmakaraka", "Amatyakaraka", "Bhratrukaraka", "Matrukaraka", "Putrakaraka", "Gnatikaraka", "Darakaraka"]
    for p in planets:
        if p in ["Rahu", "Ketu"]: continue
        for c in charas:
            rules.append({
                "rule_id": f"KB_CHARA_{c.upper()}_{p.upper()}",
                "source": "Jaimini Upadesa Sutras",
                "condition": {"type": "chara_karaka", "karaka": c, "planet": p},
                "en": f"With {p} as your {c}, it shapes your personality and life path accordingly.",
                "ta": f"{p} உங்கள் {c}-ஆக இருப்பதால், இது உங்கள் ஆளுமையையும் வாழ்க்கைப் பாதையையும் அதற்கேற்ப வடிவமைக்கிறது."
            })

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend", "kb")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "rules.json"), "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=4)
        
    print(f"Generated {len(rules)} rules.")

if __name__ == "__main__":
    generate_kb()
