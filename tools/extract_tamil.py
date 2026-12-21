import fitz

def extract_tamil(path):
    doc = fitz.open(path)
    text = doc[0].get_text() + doc[1].get_text() + doc[2].get_text()
    print(text)

if __name__ == "__main__":
    extract_tamil("reports/real_sreegeethesh_ta.pdf")
