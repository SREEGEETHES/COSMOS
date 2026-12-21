import fitz

sections_ta = [
    "பயனர் விவரங்கள்",
    "கட்டங்கள்",
    "பிரசன்னம்",
    "கிரக நிலைகள்",
    "தசா-புக்தி",
    "7 சார காரகங்கள்",
    "ஸ்திர காரகங்கள்",
    "செயல்பாட்டு பாத்திரங்கள்",
    "பாவ காரகங்கள்",
    "கர்ம மற்றும் ஆழ்மன",
    "வாழ்க்கை பகுதி கணிப்புகள்"
]

def check_sections(path, sections):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text()
    
    found = []
    for s in sections:
        if s in text:
            found.append(s)
    
    print(f"File: {path}")
    print(f"Found {len(found)}/{len(sections)} sections.")
    if len(found) < len(sections):
        missing = [s for s in sections if s not in found]
        print(f"Missing: {missing}")
    
    # Check order
    indices = [text.find(s) for s in found]
    if indices != sorted(indices):
        print("Sections are OUT OF ORDER.")
    else:
        print("Sections are in order.")

check_sections("reports/real_sreegeethesh_ta.pdf", sections_ta)
check_sections("reports/real_sreegeethesh_en.pdf", [
    "User details", "Charts", "Prasna", "Planet Positions", "Dasha-Bhukti",
    "7 Chara Karakas", "Sthira Karakas", "Functional roles", "Bhava Karakas",
    "Karmic & Subconscious", "Life-area forecasts"
])
