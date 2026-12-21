import os
from playwright.sync_api import sync_playwright

def generate_pdf_playwright(html_content: str, output_path: str):
    """Generates PDF using Playwright Chromium"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content)
        # Verify Tamil shaping renders correctly. Embedded fonts are needed in HTML.
        page.pdf(path=output_path, format="A4", print_background=True, margin={"top": "20mm", "bottom": "20mm", "left": "20mm", "right": "20mm"})
        browser.close()

def generate_pdf_reportlab(text_content: str, output_path: str):
    """Fallback using ReportLab"""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase import pdfmetrics
    
    # We must register the Tamil font for ReportLab
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont('NotoSansTamil', font_path))
    
    c = canvas.Canvas(output_path, pagesize=A4)
    if os.path.exists(font_path):
        c.setFont("NotoSansTamil", 12)
    else:
        c.setFont("Helvetica", 12)
        
    c.drawString(100, 750, text_content)
    c.save()

def generate_pdf(html_content: str, text_content: str, output_path: str):
    try:
        generate_pdf_playwright(html_content, output_path)
    except Exception as e:
        print(f"Playwright PDF generation failed: {e}. Falling back to ReportLab.")
        generate_pdf_reportlab(text_content, output_path)
