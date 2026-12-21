import fitz

def check_tamil_localization(path):
    doc = fitz.open(path)
    # Search for Career translation in Section 11
    found_career = False
    found_dasha_reason = False
    for page in doc:
        text = page.get_text()
        if "தொழில்" in text: # Career
            found_career = True
        if "காலத்தின் தாக்கம்" in text: # Dasha reason
            found_dasha_reason = True
            
    print(f"Found Career translation: {found_career}")
    print(f"Found Dasha reason translation: {found_dasha_reason}")

if __name__ == "__main__":
    check_tamil_localization("reports/real_sreegeethesh_ta.pdf")
