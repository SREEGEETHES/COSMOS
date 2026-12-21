import PyPDF2
import re

sections_en = [
    "User Details",
    "Charts",
    "Prasna",
    "Planet Positions",
    "Dasha-Bhukti",
    "7 Chara Karakas",
    "Sthira Karakas",
    "Functional Roles",
    "Bhava Karakas",
    "Karmic & Subconscious Drivers",
    "Life-area Forecasts"
]

sections_ta = [
    "பயனர் விவரங்கள்",
    "ஜாதகக் கட்டங்கள்",
    "பிரஸ்னம்",
    "கிரக நிலைகள்",
    "தசா-புக்தி",
    "7 சார காரகங்கள்",
    "ஸ்திர காரகங்கள்",
    "செயல்பாட்டுப் பாத்திரங்கள்",
    "பாவ காரகங்கள்",
    "கர்ம மற்றும் ஆழ்மன காரணிகள்",
    "வாழ்க்கைப் பகுதி கணிப்புகள்"
]

def check_pdf(path, sections):
    print(f"Checking {path}...")
    reader = PyPDF2.PdfReader(path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    
    found_sections = []
    last_index = 0
    for section in sections:
        match = re.search(re.escape(section), full_text, re.IGNORECASE)
        if match:
            found_sections.append(section)
            if match.start() < last_index:
                print(f"  Warning: Section '{section}' found out of order.")
            last_index = match.start()
        else:
            print(f"  Error: Section '{section}' NOT found.")
    
    print(f"  Found {len(found_sections)}/{len(sections)} sections.")
    return found_sections

print("English Report:")
check_pdf("reports/real_sreegeethesh_en.pdf", sections_en)
print("\nTamil Report:")
check_pdf("reports/real_sreegeethesh_ta.pdf", sections_ta)
