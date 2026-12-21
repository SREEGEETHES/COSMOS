import os
from playwright.sync_api import sync_playwright

# Inject local lib path for Chromium OS dependencies (like libnspr4.so)
local_lib = os.path.expanduser("~/.local/lib")
os.environ["LD_LIBRARY_PATH"] = f"{local_lib}:" + os.environ.get("LD_LIBRARY_PATH", "")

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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase import pdfmetrics
    from reportlab.lib.enums import TA_LEFT
    
    # We must register the Tamil font for ReportLab
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    has_font = False
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont('NotoSansTamil', font_path))
        has_font = True
    
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    
    custom_style = ParagraphStyle(
        'Custom',
        parent=styles['Normal'],
        fontName='NotoSansTamil' if has_font else 'Helvetica',
        fontSize=12,
        leading=16,
        alignment=TA_LEFT,
        wordWrap='CJK'
    )
    
    story = []
    for line in text_content.split('\n'):
        if line.strip():
            story.append(Paragraph(line, custom_style))
            story.append(Spacer(1, 10))
            
    doc.build(story)

def generate_pdf(html_content: str, text_content: str, output_path: str):
    try:
        generate_pdf_playwright(html_content, output_path)
    except Exception as e:
        print(f"Playwright PDF generation failed: {e}. Falling back to ReportLab.")
        generate_pdf_reportlab(text_content, output_path)
