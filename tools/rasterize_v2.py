import fitz  # PyMuPDF
import os

def rasterize_pdf(pdf_path, output_dir, prefix):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    doc = fitz.open(pdf_path)
    print(f"Rasterizing {pdf_path} ({len(doc)} pages)...")
    
    # Rasterize pages 1, 2, 4 and one from each section (roughly)
    pages_to_rasterize = [0, 1, 3, 5, 8, 11, 14]
    for page_num in pages_to_rasterize:
        if page_num < len(doc):
            page = doc.load_page(page_num)
            pix = page.get_pixmap()
            output_path = os.path.join(output_dir, f"{prefix}_page_{page_num+1}.png")
            pix.save(output_path)
            print(f"  Saved {output_path}")

rasterize_pdf("reports/real_sreegeethesh_en.pdf", "reports", "en")
rasterize_pdf("reports/real_sreegeethesh_ta.pdf", "reports", "ta")
