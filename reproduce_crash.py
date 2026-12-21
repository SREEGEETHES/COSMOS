from backend.engine.models import PlanetName, RasiName, ChartPosition, NakshatraData, ChartData, BirthData, Gender
from backend.report.html_builder import build_html_report

# Mock chart data
p_sun = ChartPosition(
    name=PlanetName.SUN,
    norm_degree=125.0, # Leo
    rasi_num=5,
    rasi=RasiName.LEO,
    degree_in_rasi=5.0,
    is_retrograde=False,
    nakshatra=NakshatraData(nakshatra_num=10, nakshatra_name="Magha", pada=2, lord=PlanetName.KETU, degree_in_nakshatra=5.0),
    navamsa_rasi_num=5,
    navamsa_rasi=RasiName.LEO
)

chart = ChartData(
    ayanamsa=24.0,
    julian_day_ut=2451545.0,
    tz_str="UTC",
    tz_offset_hours=0.0,
    ascendant=p_sun, # Lagna in Leo
    planets={PlanetName.SUN: p_sun, PlanetName.MOON: p_sun}, # Mocking others as Sun too for simplicity
    houses=[0.0]*12
)
# Add missing planets to avoid KeyError
for p in [PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN, PlanetName.RAHU, PlanetName.KETU]:
    chart.planets[p] = p_sun

bd = BirthData(year=2000, month=1, day=1, hour=12, minute=0, lat=13.0, lon=80.0)

try:
    report = build_html_report(chart, "en", bd)
    print("Report generated successfully.")
except Exception as e:
    print(f"Caught exception: {e}")
    import traceback
    traceback.print_exc()
