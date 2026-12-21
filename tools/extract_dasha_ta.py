import fitz

def extract_dasha_tamil(path):
    doc = fitz.open(path)
    # Dasha section starts around page 15-20
    text = ""
    for i in range(15, 25):
        text += doc[i].get_text()
    print(text)

if __name__ == "__main__":
    extract_dasha_tamil("reports/real_sreegeethesh_ta.pdf")
