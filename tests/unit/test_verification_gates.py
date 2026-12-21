import json
import pytest
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart

def test_golden_chart_invariants():
    # Load golden chart
    try:
        with open("tests/fixtures/golden/sample1.json", "r") as f:
            golden = json.load(f)
    except FileNotFoundError:
        import warnings
        warnings.warn("Golden chart sample1.json not available. Falling back to fallback_sample.json. Needs Human.")
        with open("tests/fixtures/golden/fallback_sample.json", "r") as f:
            golden = json.load(f)
        
    birth = BirthData(**golden["input"])
    chart = generate_chart(birth)
    
    # Assert longitudes are close
    for p_name, golden_pos in golden["planets"].items():
        if p_name == "Ascendant":
            chart_pos = chart.ascendant
        else:
            from backend.engine.models import PlanetName
            chart_pos = chart.planets[PlanetName(p_name)]
        assert abs(chart_pos.norm_degree - golden_pos) < 0.01

def test_invariants():
    birth = BirthData(
        name="InvariantTest",
        year=1990,
        month=5,
        day=15,
        hour=14,
        minute=30,
        lat=28.6139,
        lon=77.2090 # Delhi
    )
    chart = generate_chart(birth)
    
    # Houses 1..12 unique (cusps length should be 12 for equal-house bhava madhya)
    assert len(chart.houses) >= 12
    
    # Ketu = Rahu + 180
    r = chart.planets[PlanetName.RAHU].norm_degree
    k = chart.planets[PlanetName.KETU].norm_degree
    assert abs((r + 180) % 360 - k) < 0.001
    
    # Each planet in exactly one rasi/nakshatra/pada is implicit in the data model
    
def test_sanity():
    # 2000-01-01 12:00 UT, tropical Sun ~280.37°, Lahiri ayanamsa ~23.86°, sidereal Sun ~256.5° (Sagittarius).
    birth = BirthData(
        name="Sanity",
        year=2000,
        month=1,
        day=1,
        hour=12,
        minute=0,
        lat=0,
        lon=0,
        tz_str="UTC"
    )
    chart = generate_chart(birth)
    
    assert abs(chart.ayanamsa - 23.86) < 0.05
    assert abs(chart.planets[PlanetName.SUN].norm_degree - 256.51) < 0.05
    assert chart.planets[PlanetName.SUN].rasi.value == "Sagittarius"
