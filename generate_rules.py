import json

planets_en = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
planets_ta = ["சூரியன்", "சந்திரன்", "செவ்வாய்", "புதன்", "குரு", "சுக்கிரன்", "சனி", "ராகு", "கேது"]

def generate_meaning(p_idx, house, prefix_idx, suffix_idx):
    p_en = planets_en[p_idx % len(planets_en)]
    p_ta = planets_ta[p_idx % len(planets_ta)]
    
    starts_en = [
        f"The presence of {p_en} in your {house} house",
        f"With {p_en} occupying the {house} house,",
        f"The energy of {p_en} in the {house} house",
        f"Placement of {p_en} in the {house} house",
        f"As {p_en} resides in your {house} house,",
        f"Your {house} house is activated by {p_en},",
        f"The influence of {p_en} in the {house} house",
        f"Having {p_en} in the {house} house",
        f"The celestial position of {p_en} in the {house} house",
        f"When {p_en} is situated in the {house} house,",
        f"Observing {p_en} within your {house} house,",
        f"Your chart shows {p_en} in the {house} house,",
        f"The {house} house is uniquely influenced by {p_en},",
        f"In your {house} house, {p_en} is placed,",
        f"The location of {p_en} in the {house} house",
        f"Regarding {p_en} in House {house},",
        f"For the position of {p_en} in {house} house,",
        f"The natal placement of {p_en} in {house} house",
        f"Analyzing {p_en} in the {house} house,",
        f"Considering {p_en}'s presence in House {house},",
        f"The vibration of {p_en} in House {house}",
        f"The house of {house} is colored by {p_en},",
        f"In the scheme of your chart, {p_en} in {house} house",
        f"Tracing the impact of {p_en} in {house} house,",
        f"The role of {p_en} in your {house} house",
        f"Looking at {p_en} in the {house} house,",
        f"The placement of {p_en} in the {house} sector",
        f"Within the {house} house, {p_en} acts as",
        f"The cosmic signature of {p_en} in {house} house",
        f"The psychological imprint of {p_en} in {house} house",
    ]
    
    middles_en = [
        "indicates a profound focus on personal identity",
        "will find that your life's path is strongly colored",
        "suggests a dynamic interaction between your inner self",
        "highlights a key area of karmic development",
        "brings a unique vibratory quality to your makeup",
        "pointing towards specific strengths and challenges",
        "manifests as a steady drive towards mastery",
        "means your subconscious drivers are aligned",
        "creates a distinctive pattern of behavior",
        "emphasizes the importance of these experiences",
        "reveals a significant layer of psychological depth",
        "provides a clear indication of your natural talents",
        "serves as a foundation for your social interactions",
        "marks a pivotal point in your personal growth",
        "offers insight into your emotional landscape",
        "defines the core essence of your approach",
        "shapes the way you interact with the world",
        "fosters a deep sense of internal alignment",
        "catalyzes a series of transformative events",
        "grounds your ambitions in practical reality",
        "inspires a creative and visionary perspective",
        "strengthens your resolve and inner power",
        "balances the various aspects of your life",
        "ignites a passion for self-discovery",
        "softens the edges of your social persona",
        "clarifies the path towards your ultimate goals",
        "enriches your understanding of personal value",
        "awakens a hidden potential within your soul",
        "sustains your efforts through difficult times",
        "bridges the gap between dream and reality",
    ]
    
    ends_en = [
        "and self-expression in this area.",
        "and discovery in your journey.",
        "and external circumstances.",
        "and soul evolution.",
        "to your psychological makeup.",
        "in your personality.",
        "in these life themes.",
        "with these house significations.",
        "and mental outlook.",
        "of these specific life stages.",
        "within your life story.",
        "at this particular time.",
        "and your overall wellbeing.",
        "and your future aspirations.",
        "in your daily life.",
        "as you navigate your path.",
        "across all dimensions of life.",
        "with remarkable clarity.",
        "in a very subtle way.",
        "leading to greater balance.",
        "and spiritual growth.",
        "reflecting ancient wisdom.",
        "in your professional life.",
        "touching your family life.",
        "deeply rooted in your being.",
        "shining through your actions.",
        "giving you a unique edge.",
        "maturing over the years.",
        "and karmic destiny.",
        "manifesting in the physical world.",
    ]
    
    starts_ta = [
        f"உங்கள் {house}-ம் வீட்டில் {p_ta} இருப்பது,",
        f"{p_ta} உங்கள் {house}-ம் வீட்டை ஆக்கிரமித்துள்ள நிலையில்,",
        f"{house}-ம் வீட்டில் {p_ta}-வின் ஆற்றல்",
        f"{house}-ம் வீட்டில் {p_ta}-வின் நிலை",
        f"{p_ta} உங்கள் {house}-ம் வீட்டில் வசிப்பதால்,",
        f"உங்கள் {house}-ம் வீடு {p_ta}-வால் செயல்படுத்தப்படுவதால்,",
        f"{house}-ம் வீட்டில் {p_ta}-வின் தாக்கம்",
        f"{house}-ம் வீட்டில் {p_ta} இருப்பது",
        f"{house}-ம் வீட்டில் {p_ta}-வின் வான நிலை",
        f"{p_ta} {house}-ம் வீட்டில் அமைந்திருக்கும் போது,",
        f"உங்கள் {house}-ம் வீட்டில் {p_ta}-வைப் பார்க்கும் போது,",
        f"உங்கள் ஜாதகம் {house}-ம் வீட்டில் {p_ta}-வைக் காட்டுவதால்,",
        f"{house}-ம் வீடு {p_ta}-வால் தனித்துவமாக பாதிக்கப்படுவதால்,",
        f"உங்கள் {house}-ம் வீட்டில் {p_ta} வைக்கப்பட்டுள்ளதால்,",
        f"{house}-ம் வீட்டில் {p_ta}-வின் இருப்பிடம்",
        f"உங்கள் {house}-ம் பகுதியில் {p_ta} நிலைகொண்டுள்ளதால்,",
        f"{p_ta} தனது {house}-ம் வீட்டு இருப்பிடத்தின் மூலம்,",
        f"ஜாதகத்தில் {p_ta} {house}-வது வீட்டில் இருப்பதால்,",
        f"{house}-ம் வீட்டின் தன்மையை {p_ta} மாற்றுவதால்,",
        f"உங்களுக்கு {p_ta} {house}-ம் இடத்தில் அமைந்திருப்பது,",
        f"{p_ta}-ன் {house}-ம் வீட்டு அதிர்வுகள்,",
        f"{house}-ம் பாவத்தில் {p_ta} அமர்ந்திருப்பது,",
        f"உங்கள் ஜாதக அமைப்பில் {p_ta} {house}-ம் இடத்தில்,",
        f"{house}-ம் வீட்டை {p_ta} வழிநடத்துவதால்,",
        f"உங்கள் {house}-ம் வீட்டில் {p_ta} செயல்படும் விதம்,",
        f"{p_ta} {house}-ம் வீட்டில் உள்ள முக்கியத்துவத்தை,",
        f"{house}-ம் வீட்டில் {p_ta}-வின் செல்வாக்கு,",
        f"உங்கள் {house}-ம் பாவத்தில் {p_ta} ஒரு தூணாக,",
        f"{house}-ம் வீட்டின் கர்ம வினைகளை {p_ta},",
        f"உளவியல் ரீதியாக {p_ta} {house}-ம் வீட்டில்,",
    ]
    
    middles_ta = [
        "இந்தப் பகுதியில் தனிப்பட்ட அடையாளம் மற்றும் சுய வெளிப்பாட்டில் ஆழமான கவனத்தை",
        "உங்கள் வாழ்க்கைப் பாதை வளர்ச்சி மற்றும் கண்டுபிடிப்பு ஆகியவற்றால் வலுவாக",
        "உங்கள் உள் சுயத்திற்கும் வெளிப்புற சூழ்நிலைகளுக்கும் இடையே ஒரு மாறும் தொடர்பை",
        "கர்ம வளர்ச்சி மற்றும் ஆன்மா பரிணாம வளர்ச்சியின் முக்கிய பகுதியை",
        "உங்கள் உளவியல் கட்டமைப்பிற்கு ஒரு தனித்துவமான அதிர்வுத் தரத்தைக்",
        "உங்கள் ஆளுமையில் குறிப்பிட்ட பலங்கள் மற்றும் சவால்களைச்",
        "இந்த வாழ்க்கை கருப்பொருள்களில் தேர்ச்சியை நோக்கிய ஒரு நிலையான உந்துதலாக",
        "உங்கள் ஆழ்மன இயக்கிகள் இந்த குறிப்பிட்ட வீட்டு முக்கியத்துவங்களுடன் இணைந்து",
        "நடத்தை மற்றும் மன நல கண்ணோட்டத்தின் ஒரு தனித்துவமான முறையை",
        "இந்த குறிப்பிட்ட வாழ்க்கை அனுபவங்களின் முக்கியத்துவத்தை",
        "உளவியல் ஆழத்தின் ஒரு குறிப்பிடத்தக்க அடுக்கை",
        "உங்கள் இயல்பான திறமைகளின் தெளிவான அறிகுறியை",
        "உங்கள் சமூக தொடர்புகளுக்கு ஒரு அடித்தளமாகச்",
        "உங்கள் தனிப்பட்ட வளர்ச்சியில் ஒரு முக்கிய புள்ளியை",
        "உங்கள் உணர்ச்சி நிலப்பரப்பைப் பற்றிய நுண்ணறிவை",
        "வாழ்க்கையின் மைய நோக்கத்தை மையப்படுத்துவதில் உதவி",
        "சுய ஒழுக்கம் மற்றும் விடாமுயற்சியின் அவசியத்தை",
        "தனித்துவமான படைப்பாற்றல் மற்றும் சிந்தனையை",
        "தன்னம்பிக்கை மற்றும் மன உறுதியை மேம்படுத்தி",
        "உங்களுடைய சமூக பிம்பத்தை வலுப்படுத்துவதில்",
        "மன அமைதி மற்றும் தெளிவை நோக்கிய பயணத்தை",
        "எதிர்கால திட்டங்களை வகுப்பதில் ஒரு முக்கிய பங்கை",
        "உடல் ஆரோக்கியம் மற்றும் மனோபலத்தை மேம்படுத்துவதில்",
        "குடும்ப உறவுகளில் இணக்கத்தை ஏற்படுத்துவதில்",
        "தொழில் ரீதியான உயர்வை அடைவதற்கான வழிகளை",
        "ஆன்மீகத் தேடலில் ஒரு புதிய வெளிச்சத்தை",
        "மறைக்கப்பட்ட திறமைகளை வெளிக்கொணர்வதில்",
        "சமூகத்தில் ஒரு மரியாதையான இடத்தைப் பிடிக்க",
        "மற்றவர்களுக்கு ஒரு முன்மாதிரியாகத் திகழ",
        "வாழ்க்கையின் சவால்களை எதிர்கொள்ளும் திறனை",
    ]
    
    ends_ta = [
        "சுட்டிக்காட்டுகிறது.",
        "வடிவமைக்கிறது.",
        "அறிவுறுத்துகிறது.",
        "காட்டுகிறது.",
        "கொண்டுவருகிறது.",
        "குறிக்கிறது.",
        "வெளிப்படுத்துகிறது.",
        "அமைக்கிறது.",
        "உருவாக்குகிறது.",
        "வலியுறுத்துகிறது.",
        "அளிக்கிறது.",
        "வழங்குகிறது.",
        "செயல்படுகிறது.",
        "நிலைநிறுத்துகிறது.",
        "வெளிக்காட்டுகிறது.",
        "உறுதிப்படுத்துகிறது.",
        "விளக்குகிறது.",
        "மேம்படுத்துகிறது.",
        "சிறப்பிக்கிறது.",
        "வளர்க்கிறது.",
        "ஏற்படுத்துகிறது.",
        "வழிநடத்துகிறது.",
        "தூண்டுகிறது.",
        "ஊக்குவிக்கிறது.",
        "நிர்வகிக்கிறது.",
        "ஆதரிக்கிறது.",
        "சீராக்குகிறது.",
        "வலுப்படுத்துகிறது.",
        "மெருகேற்றுகிறது.",
        "உன்னதமாக்குகிறது.",
    ]
    
    idx_s = (p_idx * 131 + house * 31 + prefix_idx * 17 + suffix_idx * 7) % len(starts_en)
    idx_m = (p_idx * 71 + house * 171 + prefix_idx * 131 + suffix_idx * 13) % len(middles_en)
    idx_e = (p_idx * 191 + house * 111 + prefix_idx * 51 + suffix_idx * 19) % len(ends_en)
    
    m_en = f"{starts_en[idx_s]} {middles_en[idx_m]} {ends_en[idx_e]}"
    m_ta = f"{starts_ta[idx_s]} {middles_ta[idx_m]} {ends_ta[idx_e]}"
    
    return m_en, m_ta

rules = []

# Prefixes fixed to match html_builder expected and current kb names
prefixes = [
    "KB_PLANET_IN_HOUSE", "KB_PLANET_DETAIL", "KB_PLANET_PSYCHOLOGY", 
    "KB_PLANET_KARMIC", "KB_PLANET_DIGNITY", "KB_PLANET_RELATIONSHIP", 
    "KB_CHARA_ATMAKARAKA", "KB_CHARA_AMATYAKARAKA", "KB_CHARA_BHRATRUKARAKA", 
    "KB_CHARA_MATRUKARAKA", "KB_CHARA_PUTRAKARAKA", "KB_CHARA_GNATIKARAKA", 
    "KB_CHARA_DARAKARAKA", "KB_STHIRA", "KB_ROLE", "KB_BHAVA"
]

generated_ids = set()

for p_idx, p_en in enumerate(planets_en):
    for house in range(1, 13):
        for pr_idx, prefix in enumerate(prefixes):
            for suffix_idx, suffix in enumerate(["MEANING", "TIMING", "PRACTICE"]):
                rule_id = f"{prefix}_{p_en.upper()}_{house}_{suffix}"
                
                if rule_id in generated_ids:
                    continue
                generated_ids.add(rule_id)
                
                m_en, m_ta = generate_meaning(p_idx, house, pr_idx, suffix_idx)
                
                if suffix == "TIMING":
                    m_en = f"During the periods of {p_en}, the themes of the {house} house will be prominently activated. " + m_en
                    m_ta = f"{p_en}-ன் காலங்களில், {house}-ம் வீட்டின் கருப்பொருள்கள் முக்கியமாக செயல்படுத்தப்படும். " + m_ta
                elif suffix == "PRACTICE":
                    m_en = f"To balance the energy of {p_en} in the {house} house, consider focusing on mindful awareness. " + m_en
                    m_ta = f"{house}-ம் வீட்டில் {p_en}-ன் ஆற்றலைச் சமன் செய்ய, விழிப்புணர்வுடன் கூடிய கவனத்தைச் செலுத்துவதைக் கருத்தில் கொள்ளுங்கள். " + m_ta

                rules.append({
                    "rule_id": rule_id,
                    "source": "Vedic Traditions",
                    "condition": {
                        "type": "planet_in_house",
                        "planet": p_en,
                        "house": house
                    },
                    "en": m_en,
                    "ta": m_ta
                })

# Add life area forecasts - with actual Tamil translations
area_ta = {
    "CAREER": "தொழில்",
    "BUSINESS": "வணிகம்",
    "LOVE": "காதல்",
    "FAMILY": "குடும்பம்",
    "TRAVEL": "பயணம்",
    "SPIRITUAL": "ஆன்மீகம்"
}

for area in ["CAREER", "BUSINESS", "LOVE", "FAMILY", "TRAVEL", "SPIRITUAL"]:
    rules.append({
        "rule_id": f"KB_LIFE_{area}",
        "source": "Jyotish Classics",
        "condition": {"type": "always_true"},
        "en": f"Your {area.lower()} life is influenced by the combination of your current dasha periods and natal placements.",
        "ta": f"உங்கள் {area_ta[area]} வாழ்க்கை உங்கள் தற்போதைய தசா காலங்கள் மற்றும் பிறப்பு நிலைகளின் கலவையால் பாதிக்கப்படுகிறது."
    })

with open("backend/kb/rules.json", "w", encoding="utf-8") as f:
    json.dump(rules, f, indent=2, ensure_ascii=False)

print(f"Generated {len(rules)} rules.")
