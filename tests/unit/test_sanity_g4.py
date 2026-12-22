import pytest
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart
import swisseph as swe

def test_sanity_gate_g4():
    # G4 Sanity: 2000-01-01 12:00 UT, tropical Sun ~280.37°, Lahiri ayanamsa ~23.86°, sidereal Sun ~256.5° (Sagittarius).
    
    # 2000-01-01 12:00 UT
    # lat/lon don't matter for planetary positions in UT
    birth = BirthData(
        name="SanityG4",
        year=2000,
        month=1,
        day=1,
        hour=12,
        minute=0,
        second=0,
        lat=0,
        lon=0,
        tz_str="UTC"
    )
    
    chart = generate_chart(birth)
    
    # Lahiri Ayanamsa
    assert abs(chart.ayanamsa - 23.86) < 0.05
    
    # Sidereal Sun
    sun_pos = chart.planets[PlanetName.SUN].norm_degree
    assert abs(sun_pos - 256.5) < 0.1
    
    # Tropical Sun = Sidereal Sun + Ayanamsa
    tropical_sun = (sun_pos + chart.ayanamsa) % 360
    assert abs(tropical_sun - 280.37) < 0.1
    
    print(f"G4 Sanity Passed: Ayanamsa={chart.ayanamsa}, Sidereal Sun={sun_pos}, Tropical Sun={tropical_sun}")

if __name__ == "__main__":
    test_sanity_gate_g4()
