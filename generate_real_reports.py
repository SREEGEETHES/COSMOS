import json
import os
from backend.engine.models import BirthData, Gender
from backend.engine.core import generate_chart
from backend.report.html_builder import build_html_report
from backend.report.text_builder import build_text_report
from backend.report.pdf_generator import generate_pdf

def create_reports():
    with open("tests/fixtures/golden/real_jhora_sreegeethesh.json", "r") as f:
        golden = json.load(f)
    
    input_data = golden["input"]
    year, month, day = map(int, input_data["date"].split('-'))
    time_parts = input_data["time"].split(':')
    hour, minute = int(time_parts[0]), int(time_parts[1])
    
    bd = BirthData(
        name=input_data["name"],
        gender=Gender.MALE,
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        lat=input_data["lat"],
        lon=input_data["lon"],
        tz_str="Asia/Kolkata"
    )
    
    chart = generate_chart(bd)
    
    if not os.path.exists("reports"):
        os.makedirs("reports")
        
    for lang in ["en", "ta"]:
        print(f"Generating {lang} report...")
        html = build_html_report(chart, lang, bd)
        text = build_text_report(chart, lang)
        output_path = f"reports/real_sreegeethesh_{lang}.pdf"
        generate_pdf(html, text, output_path)
        print(f"Report saved to {output_path}")

if __name__ == "__main__":
    create_reports()
