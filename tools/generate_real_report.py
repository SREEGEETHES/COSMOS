import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.engine.core import generate_chart
from backend.engine.models import BirthData
from backend.report.html_builder import build_html_report
from backend.report.pdf_generator import generate_pdf_playwright

def main():
    json_path = os.path.join("tests", "fixtures", "golden", "real_jhora_sreegeethesh.json")
    with open(json_path, "r") as f:
        data = json.load(f)["input"]
    
    y, m, d = map(int, data["date"].split("-"))
    hh, mm, ss = map(int, data["time"].split(":"))
    
    # Adding 'place' which is not in standard BirthData but we added it as kwargs? Wait, BirthData doesn't have place.
    # We will just pass lat, lon.
    bd = BirthData(
        name=data["name"],
        gender=data["gender"],
        year=y,
        month=m,
        day=d,
        hour=hh,
        minute=mm,
        place=data.get("place", ""),
        lat=data["lat"],
        lon=data["lon"],
        tz_str=data["tz"]
    )
    
    chart = generate_chart(bd)

    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)

    for lang in ["en", "ta"]:
        html = build_html_report(chart, lang=lang, bd=bd)
        pdf_path = os.path.join(reports_dir, f"real_sreegeethesh_{lang}.pdf")
        generate_pdf_playwright(html, pdf_path)
        print(f"Generated {pdf_path}")

if __name__ == "__main__":
    main()
