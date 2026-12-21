from backend.engine.models import ChartData, BirthData, Gender
from backend.engine.core import generate_chart
from backend.report.html_builder import generate_svg_chart

bd = BirthData(name="Test", gender=Gender.MALE, year=2004, month=8, day=4, hour=17, minute=55, place="Thiruthani", lat=13.18, lon=79.59, tz_offset_hours=5.5)
chart = generate_chart(bd)
svg = generate_svg_chart(chart, "Rasi Chart", False, "en")
print("D1 SVG sample:")
print(svg[:1000])
if "Nak" in svg or "Ash" in svg or "Mag" in svg: # Sample nakshatra prefixes
    print("Found something that looks like a nakshatra label in D1")
else:
    print("NO nakshatra label found in D1")

svg_d9 = generate_svg_chart(chart, "Navamsa Chart", True, "en")
print("\nD9 SVG sample:")
print(svg_d9[:1000])
if "Nak" in svg_d9 or "Ash" in svg_d9 or "Mag" in svg_d9:
    print("Found something that looks like a nakshatra label in D9")
else:
    print("NO nakshatra label found in D9")
