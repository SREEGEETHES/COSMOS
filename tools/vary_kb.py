import json

VARIATIONS = [
    "brings a unique vibratory quality to your makeup",
    "reveals a significant layer of psychological depth",
    "offers insight into your emotional landscape",
    "marks a pivotal point in your personal growth",
    "highlights a key area of karmic development",
    "suggests a dynamic interaction between your inner self and your outer world",
    "emphasizes the importance of these experiences",
    "serves as a foundation for your social interactions",
    "provides a clear indication of your natural talents",
    "shapes your approach to life's challenges"
]

ENDING_VARIATIONS = [
    "of these specific life stages.",
    "to your psychological makeup.",
    "within your life story.",
    "and your soul evolution.",
    "and your future aspirations.",
    "and your overall wellbeing.",
    "in your journey.",
    "with these house significations.",
    "and discovery in your journey.",
    "and personal evolution."
]

def vary_kb():
    with open("backend/kb/rules.json", "r", encoding="utf-8") as f:
        rules = json.load(f)
        
    for i, rule in enumerate(rules):
        if "en" in rule:
            text = rule["en"]
            repetitive_phrases = [
                "brings a unique vibratory quality",
                "marks a pivotal point",
                "creates a distinctive pattern",
                "emphasizes the importance",
                "During the periods of",
                "To balance the energy"
            ]
            
            needs_variation = any(p in text for p in repetitive_phrases)
            
            if needs_variation:
                # Find the base part (e.g. "Your chart shows Sun in the 1 house, ")
                if ", " in text:
                    parts = text.split(", ")
                    prefix = parts[0]
                elif " in the " in text:
                    prefix = text.split(". ")[0] if ". " in text else text
                else:
                    prefix = text
                    
                # Cycle through variations based on rule index
                v1 = VARIATIONS[i % len(VARIATIONS)]
                v2 = ENDING_VARIATIONS[(i + 7) % len(ENDING_VARIATIONS)]
                
                # Create a new sentence structure
                if "MEANING" in rule["rule_id"]:
                    rule["en"] = f"{prefix}, {v1} {v2}"
                elif "TIMING" in rule["rule_id"]:
                    rule["en"] = f"When the periods of this planet arrive, {v1} will manifest {v2}"
                else: # PRACTICE
                    rule["en"] = f"For best results, consider how {v1} connects {v2}"
                    
        if "ta" in rule:
            text_ta = rule["ta"]
            needs_variation_ta = any(p in text_ta for p in ["அதிர்வுத் தரத்தைக்", "மைய புள்ளியை", "முக்கியத்துவத்தை"])
            
            if needs_variation_ta:
                if ", " in text_ta:
                    prefix_ta = text_ta.split(", ")[0]
                else:
                    prefix_ta = text_ta
                    
                v1_ta = [
                    "உங்கள் ஆளுமையில் ஒரு தனித்துவமான தன்மையைக் கொண்டுவருகிறது",
                    "உளவியல் ரீதியான ஆழமான மாற்றத்தை ஏற்படுத்துகிறது",
                    "உணர்ச்சி ரீதியான நிலப்பரப்பைப் பற்றிய நுண்ணறிவை வழங்குகிறது",
                    "தனிப்பட்ட வளர்ச்சியில் ஒரு முக்கிய கட்டத்தைக் குறிக்கிறது",
                    "கர்ம வினைகளின் முக்கியப் பகுதியை உருவாக்குகிறது",
                    "உள் சுயத்திற்கும் வெளி உலகிற்கும் இடையே ஒரு தொடர்பை ஏற்படுத்துகிறது",
                    "இந்த அனுபவங்களின் முக்கியத்துவத்தை வலியுறுத்துகிறது",
                    "சமூக தொடர்புகளுக்கு ஒரு அடிப்படையாக அமைகிறது",
                    "உங்கள் இயற்கையான திறமைகளை வெளிப்படுத்துகிறது",
                    "வாழ்க்கை சவால்களை எதிர்கொள்ளும் முறையை வடிவமைக்கிறது"
                ][i % 10]
                
                rule["ta"] = f"{prefix_ta}, {v1_ta}."
                
    with open("backend/kb/rules.json", "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    vary_kb()
