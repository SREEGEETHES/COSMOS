from backend.engine.models import BirthData
from backend.engine.core import generate_chart
from backend.report.html_builder import build_html_report
import tools.audit_report

bd = BirthData(name="Test", year=2000, month=1, day=1, hour=12, minute=0, lat=13.0, lon=80.0)
chart = generate_chart(bd)
html = build_html_report(chart, "en")
with open("test_report.html", "w") as f:
    f.write(html)
tools.audit_report.audit_html("test_report.html")
