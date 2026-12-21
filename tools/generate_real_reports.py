import os
import json
from backend.engine.models import BirthData, Gender
from backend.engine.core import generate_chart
from backend.report.html_builder import build_html_report
from backend.report.text_builder import build_text_report
from backend.report.pdf_generator import generate_pdf

def generate():
    # Load real data
    with open("tests/fixtures/golden/real_jhora_sreegeethesh.json", "r") as f:
        golden = json.load(f)
        
    input_data = golden["input"]
    # input: {"name": "Sreegeethesh", "gender": "male", "date": "2004-08-04", "time": "17:55:00",
    #         "place": "Thiruthani, Tamil Nadu", "lat": 13.17594, "lon": 79.61637, "tz": "+05:30", "ayanamsa": "Lahiri"}
    
    date_parts = input_data["date"].split("-")
    time_parts = input_data["time"].split(":")
    
    bd = BirthData(
        name=input_data["name"],
        gender=Gender.MALE if input_data["gender"] == "male" else Gender.FEMALE,
        year=int(date_parts[0]),
        month=int(date_parts[1]),
        day=int(date_parts[2]),
        hour=int(time_parts[0]),
        minute=int(time_parts[1]),
        second=int(time_parts[2]),
        place=input_data["place"],
        lat=input_data["lat"],
        lon=input_data["lon"],
        tz_str=input_data["tz"]
    )
    
    chart = generate_chart(bd)
    
    if not os.path.exists("reports"):
        os.makedirs("reports")
        
    for lang in ["en", "ta"]:
        print(f"Generating real_sreegeethesh_{lang}.pdf...")
        html = build_html_report(chart, lang, bd)
        text = build_text_report(chart, lang)
        output_path = f"reports/real_sreegeethesh_{lang}.pdf"
        generate_pdf(html, text, output_path)
        print(f"Done: {output_path}")

if __name__ == "__main__":
    generate()
