import fitz

def check_svg_labels(path):
    doc = fitz.open(path)
    # Rasi chart is on page 4, Navamsa on page 4/5
    for i in range(3, 6):
        text = doc[i].get_text()
        print(f"--- Page {i+1} ---")
        print(text)

if __name__ == "__main__":
    check_svg_labels("reports/real_sreegeethesh_en.pdf")
