import json
import hashlib

def get_variation(base_text, seed, lang='en'):
    if lang == 'en':
        v1s = [
            "brings a unique vibratory quality to your makeup",
            "reveals a significant layer of psychological depth",
            "offers insight into your emotional landscape",
            "marks a pivotal point in your personal growth",
            "highlights a key area of karmic development",
            "suggests a dynamic interaction between your inner self and your outer world",
            "emphasizes the importance of these experiences",
            "serves as a foundation for your social interactions",
            "provides a clear indication of your natural talents",
            "shapes your approach to life's challenges",
            "strengthens your resolve and inner power",
            "awakens a hidden potential within your soul",
            "clarifies the path towards your ultimate goals",
            "bridges the gap between dream and reality",
            "fosters a deep sense of internal alignment",
            "grounds your ambitions in practical reality",
            "ignites a passion for self-discovery",
            "maturing over the years",
            "sustains your efforts through difficult times",
            "defines the core essence of your approach",
            "reflects ancient wisdom",
            "shining through your actions",
            "manifesting in the physical world",
            "as you navigate your path",
            "leading to greater balance",
            "softens the edges of your social persona",
            "provides a perspective on your life's work",
            "resonates with your deepest values",
            "points towards specific strengths and challenges",
            "with remarkable clarity",
            "in a very subtle way",
            "across all dimensions of life"
        ]
        v2s = [
            "of these specific life stages.",
            "to your psychological makeup.",
            "within your life story.",
            "and your soul evolution.",
            "and your future aspirations.",
            "and your overall wellbeing.",
            "in your journey.",
            "with these house significations.",
            "and discovery in your journey.",
            "and personal evolution.",
            "at this particular time.",
            "reflecting ancient wisdom.",
            "maturing over the years.",
            "as you navigate your path.",
            "leading to greater balance.",
            "in your daily life.",
            "in your professional life.",
            "in your spiritual quest.",
            "within your family dynamics.",
            "in your social interactions.",
            "across all areas of existence.",
            "in the face of adversity.",
            "to achieve lasting success.",
            "for deep transformation.",
            "in the tapestry of your life.",
            "to unlock new opportunities.",
            "for personal empowerment.",
            "in the dance of the cosmos.",
            "shaping your destiny.",
            "revealing your true potential.",
            "enhancing your self-awareness.",
            "grounding your vision."
        ]
    else: # Tamil
        v1s = [
            "உங்கள் ஆளுமையில் ஒரு தனித்துவமான தன்மையைக் கொண்டுவருகிறது",
            "உளவியல் ரீதியான ஆழமான மாற்றத்தை ஏற்படுத்துகிறது",
            "உணர்ச்சி ரீதியான நிலப்பரப்பைப் பற்றிய நுண்ணறிவை வழங்குகிறது",
            "தனிப்பட்ட வளர்ச்சியில் ஒரு முக்கிய கட்டத்தைக் குறிக்கிறது",
            "கர்ம வினைகளின் முக்கியப் பகுதியை உருவாக்குகிறது",
            "உள் சுயத்திற்கும் வெளி உலகிற்கும் இடையே ஒரு தொடர்பை ஏற்படுத்துகிறது",
            "இந்த அனுபவங்களின் முக்கியத்துவத்தை வலியுறுத்துகிறது",
            "சமூக தொடர்புகளுக்கு ஒரு அடிப்படையாக அமைகிறது",
            "உங்கள் இயற்கையான திறமைகளை வெளிப்படுத்துகிறது",
            "வாழ்க்கை சவால்களை எதிர்கொள்ளும் முறையை வடிவமைக்கிறது",
            "உங்கள் உறுதியையும் உள் வலிமையையும் வலுப்படுத்துகிறது",
            "உங்கள் ஆன்மாவிற்குள் ஒரு மறைந்திருக்கும் திறனைத் தூண்டுகிறது",
            "உங்கள் இறுதி இலக்குகளை நோக்கிய பாதையைத் தெளிவுபடுத்துகிறது",
            "கனவுக்கும் யதார்த்தத்திற்கும் இடையிலான இடைவெளியைக் குறைக்கிறது",
            "உள் சீரமைப்பின் ஆழமான உணர்வை வளர்க்கிறது",
            "உங்கள் லட்சியங்களை நடைமுறை யதார்த்தத்தில் நிறுவுகிறது",
            "சுய-கண்டுபிடிப்பிற்கான ஆர்வத்தைத் தூண்டுகிறது",
            "ஆண்டுகள் செல்லச் செல்ல முதிர்ச்சியடைகிறது",
            "கடினமான காலங்களில் உங்கள் முயற்சிகளைத் தாங்கி நிற்கிறது",
            "உங்கள் அணுகுமுறையின் மைய சாரத்தை வரையறுக்கிறது",
            "பண்டைய ஞானத்தைப் பிரதிபலிக்கிறது",
            "உங்கள் செயல்களின் மூலம் பிரகாசிக்கிறது",
            "உடல் உலகில் வெளிப்படுகிறது",
            "நீங்கள் உங்கள் பாதையில் செல்லும்போது",
            "அதிக சமநிலைக்கு வழிவகுக்கிறது",
            "உங்கள் சமூக ஆளுமையின் விளிம்புகளை மென்மையாக்குகிறது",
            "உங்கள் வாழ்க்கைப் பணி குறித்த பார்வையை வழங்குகிறது",
            "உங்கள் ஆழமான மதிப்புகளுடன் எதிரொலிக்கிறது",
            "குறிப்பிட்ட பலங்கள் மற்றும் சவால்களை சுட்டிக்காட்டுகிறது",
            "குறிப்பிடத்தக்க தெளிவுடன்",
            "மிகவும் நுட்பமான வழியில்",
            "வாழ்க்கையின் அனைத்து பரிமாணங்களிலும்"
        ]
        v2s = [
            "இந்த குறிப்பிட்ட வாழ்க்கை நிலைகளில்.",
            "உங்கள் உளவியல் கட்டமைப்பிற்கு.",
            "உங்கள் வாழ்க்கை கதைக்குள்.",
            "மற்றும் உங்கள் ஆன்ம பரிணாம வளர்ச்சிக்கு.",
            "மற்றும் உங்கள் எதிர்கால அபிலாஷைகளுக்கு.",
            "மற்றும் உங்கள் ஒட்டுமொத்த நல்வாழ்வுக்கு.",
            "உங்கள் பயணத்தில்.",
            "இந்த பாவ முக்கியத்துவங்களுடன்.",
            "மற்றும் உங்கள் பயணத்தில் கண்டுபிடிப்புடன்.",
            "மற்றும் தனிப்பட்ட பரிணாம வளர்ச்சியில்.",
            "இந்த குறிப்பிட்ட நேரத்தில்.",
            "பண்டைய ஞானத்தைப் பிரதிபலிக்கும் வகையில்.",
            "ஆண்டுகள் செல்லச் செல்ல முதிர்ச்சியடையும் போது.",
            "நீங்கள் உங்கள் பாதையில் செல்லும்போது.",
            "அதிக சமநிலைக்கு வழிவகுக்கும்.",
            "உங்கள் அன்றாட வாழ்க்கையில்.",
            "உங்கள் தொழில் வாழ்க்கையில்.",
            "உங்கள் ஆன்மீக தேடலில்.",
            "உங்கள் குடும்ப இயக்கவியலுக்குள்.",
            "உங்கள் சமூக தொடர்புகளில்.",
            "இருப்பின் அனைத்து பகுதிகளிலும்.",
            "துன்பங்களை எதிர்கொள்ளும் போது.",
            "நிலையான வெற்றியை அடைய.",
            "ஆழமான மாற்றத்திற்காக.",
            "உங்கள் வாழ்க்கையின் சித்திரத்தில்.",
            "புதிய வாய்ப்புகளைத் திறக்க.",
            "தனிப்பட்ட அதிகாரமளித்தலுக்கு.",
            "பிரபஞ்சத்தின் நடனத்தில்.",
            "உங்கள் விதியை வடிவமைப்பதில்.",
            "உங்கள் உண்மையான திறனை வெளிப்படுத்துவதில்.",
            "உங்கள் சுய விழிப்புணர்வை மேம்படுத்துவதில்.",
            "உங்கள் பார்வையை நிலைநிறுத்துவதில்."
        ]
    
    idx1 = seed % len(v1s)
    idx2 = (seed // len(v1s)) % len(v2s)
    
    # Try to extract the first part of base_text before a comma or period
    if ', ' in base_text:
        prefix = base_text.split(', ')[0]
    elif '. ' in base_text:
        prefix = base_text.split('. ')[0]
    else:
        prefix = base_text
        
    if lang == 'en':
        return f"{prefix}, {v1s[idx1]} {v2s[idx2]}"
    else:
        return f"{prefix}, {v1s[idx1]} {v2s[idx2]}"

def fix_repetition():
    with open("backend/kb/rules.json", "r", encoding="utf-8") as f:
        rules = json.load(f)
        
    for rule in rules:
        rid = rule["rule_id"]
        seed = int(hashlib.md5(rid.encode()).hexdigest(), 16)
        
        if "en" in rule:
            rule["en"] = get_variation(rule["en"], seed, 'en')
        if "ta" in rule:
            rule["ta"] = get_variation(rule["ta"], seed, 'ta')
            
    with open("backend/kb/rules.json", "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)
    print("Fixed KB repetition!")

if __name__ == "__main__":
    fix_repetition()
