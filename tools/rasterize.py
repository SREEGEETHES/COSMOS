import fitz
import os

def rasterize_pdf(path, prefix):
    doc = fitz.open(path)
    for i in range(len(doc)):
        page = doc[i]
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        pix.save(f"reports/{prefix}_page_{i+1}.png")
    print(f"Rasterized {len(doc)} pages of {path}")

rasterize_pdf("reports/real_sreegeethesh_en.pdf", "en")
rasterize_pdf("reports/real_sreegeethesh_ta.pdf", "ta")
