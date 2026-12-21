
from backend.engine.models import ChartData, PlanetName, RasiName, ChartPosition, NakshatraData
from backend.report.html_builder import build_html_report

def test_own_sign_dignity():
    # Mock a chart with Sun in Leo
    sun_pos = ChartPosition(
        name=PlanetName.SUN,
        norm_degree=135.0, # Leo
        degree_in_rasi=15.0,
        rasi=RasiName.LEO,
        rasi_num=5,
        nakshatra=NakshatraData(nakshatra_name="Magha", lord=PlanetName.KETU, degree_in_nakshatra=1.0, pada=1),
        navamsa_rasi=RasiName.ARIES,
        navamsa_rasi_num=1,
        is_retrograde=False
    )
    
    chart = ChartData(
        ayanamsa=23.0,
        julian_day_ut=2451545.0,
        tz_str="UTC",
        tz_offset_hours=0.0,
        ascendant=sun_pos, # Simplified
        planets={PlanetName.SUN: sun_pos},
        houses=[0.0]*12
    )
    
    # This should not crash
    from backend.report.html_builder import TRANSLATIONS
    # We need to mock a few more things if we want to call the whole build_html_report,
    # but let's just call calc_dignity.
    
    # We need to reach the part where calc_dignity is defined.
    # It's inside build_html_report.
    
    try:
        build_html_report(chart)
        print("Success!")
    except Exception as e:
        print(f"Crashed with: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_own_sign_dignity()
