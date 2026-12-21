import fitz
import sys

def rasterize(pdf_path, lang):
    doc = fitz.open(pdf_path)
    for p in [0, 1, 3, 5, 8]:
        if p < len(doc):
            page = doc.load_page(p)
            pix = page.get_pixmap()
            pix.save(f"reports/{lang}_page_{p+1}.png")
            print(f"Saved reports/{lang}_page_{p+1}.png")

rasterize("reports/real_sreegeethesh_en.pdf", "en")
rasterize("reports/real_sreegeethesh_ta.pdf", "ta")
