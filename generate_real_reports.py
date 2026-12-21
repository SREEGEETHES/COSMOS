import os
import sys
import json
from backend.engine.core import generate_chart
from backend.engine.models import BirthData, Gender
from backend.report.html_builder import build_html_report
from backend.report.text_builder import build_text_report
from backend.report.pdf_generator import generate_pdf

def main():
    with open("tests/fixtures/golden/real_jhora_sreegeethesh.json", "r") as f:
        golden = json.load(f)
    
    inp = golden["input"]
    bd = BirthData(
        name=inp["name"],
        gender=Gender.MALE,
        year=int(inp["date"].split("-")[0]),
        month=int(inp["date"].split("-")[1]),
        day=int(inp["date"].split("-")[2]),
        hour=int(inp["time"].split(":")[0]),
        minute=int(inp["time"].split(":")[1]),
        place=inp["place"],
        lat=inp["lat"],
        lon=inp["lon"],
        tz_offset_hours=5.5 # +05:30
    )
    
    chart = generate_chart(bd)
    
    # English Report
    html_en = build_html_report(chart, "en", bd)
    text_en = build_text_report(chart, "en")
    os.makedirs("reports", exist_ok=True)
    generate_pdf(html_en, text_en, "reports/real_sreegeethesh_en.pdf")
    
    # Tamil Report
    html_ta = build_html_report(chart, "ta", bd)
    text_ta = build_text_report(chart, "ta")
    generate_pdf(html_ta, text_ta, "reports/real_sreegeethesh_ta.pdf")
    
    print("Reports generated in reports/ directory.")

if __name__ == "__main__":
    main()
