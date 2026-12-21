import pytest
from backend.engine.models import BirthData, PlanetName, RasiName
from backend.engine.core import generate_chart, resolve_timezone

def test_resolve_timezone():
    assert resolve_timezone(13.0827, 80.2707) == "Asia/Kolkata" # Chennai

def test_generate_chart():
    birth = BirthData(
        name="Test",
        year=2000,
        month=1,
        day=1,
        hour=12,
        minute=0,
        lat=13.0827,
        lon=80.2707
    )
    chart = generate_chart(birth)
    
    assert chart.tz_str == "Asia/Kolkata"
    assert chart.tz_offset_hours == 5.5
    assert "Sun" in [p.value for p in chart.planets.keys()]
    
    # Sun should be in Sagittarius in Jan 1, 2000
    sun = chart.planets[PlanetName.SUN]
    assert sun.rasi == RasiName.SAGITTARIUS
    
    # Ketu is opposite Rahu
    rahu = chart.planets[PlanetName.RAHU]
    ketu = chart.planets[PlanetName.KETU]
    assert abs((rahu.norm_degree + 180.0) % 360.0 - ketu.norm_degree) < 0.001
