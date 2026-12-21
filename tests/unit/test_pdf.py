import pytest
import os
from backend.report.pdf_generator import generate_pdf
from backend.engine.models import BirthData
from backend.engine.core import generate_chart
from backend.report.html_builder import build_html_report

def test_generate_pdf(tmp_path):
    output_path = str(tmp_path / "test.pdf")
    
    birth = BirthData(
        name="Test",
        year=1990,
        month=4,
        day=15,
        hour=6,
        minute=0,
        lat=28.6139,
        lon=77.2090
    )
    chart = generate_chart(birth)
    
    html = build_html_report(chart, "ta")
    text = "Fallback text"
    
    generate_pdf(html, text, output_path)
    
    assert os.path.exists(output_path)
    assert os.path.getsize(output_path) > 0
