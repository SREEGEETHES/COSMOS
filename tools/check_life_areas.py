import fitz
doc = fitz.open("reports/real_sreegeethesh_ta.pdf")
full_text = "".join([p.get_text() for p in doc])
for area in ["Career", "Business", "Love", "Family", "Travel", "Spiritual"]:
    if area in full_text:
        print(f"Hardcoded English life area found: {area}")
