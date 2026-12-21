import sys
from PyPDF2 import PdfReader

def check_pdf(path):
    reader = PdfReader(path)
    print(f"{path}: {len(reader.pages)} pages")

check_pdf("tests/screenshots/report_en.pdf")
check_pdf("tests/screenshots/report_ta.pdf")
