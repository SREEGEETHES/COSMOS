import fitz
for path in ["reports/real_sreegeethesh_en.pdf", "reports/real_sreegeethesh_ta.pdf"]:
    doc = fitz.open(path)
    found = False
    for page in doc:
        if "PlanetName." in page.get_text():
            print(f"PlanetName. found in {path}")
            found = True
            break
    if not found:
        print(f"No PlanetName. found in {path}")
