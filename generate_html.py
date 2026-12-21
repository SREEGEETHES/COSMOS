from backend.engine.core import generate_chart
from backend.engine.models import BirthData
from backend.report.html_builder import build_html_report

data = BirthData(
    name="Test",
    gender="male",
    year=1990,
    month=1,
    day=1,
    hour=12,
    minute=0,
    lat=13.0827,
    lon=80.2707,
    tz_str="Asia/Kolkata"
)

chart = generate_chart(data)
html = build_html_report(chart, "en")
with open("test_report.html", "w") as f:
    f.write(html)
