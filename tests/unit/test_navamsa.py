import pytest
from backend.engine.models import PlanetName, RasiName
from backend.engine.core import calculate_chart_position

def test_navamsa_calculation():
    # Aries 1 degree -> Aries
    pos = calculate_chart_position(PlanetName.SUN, 1.0, 1.0)
    assert pos.rasi == RasiName.ARIES
    assert pos.navamsa_rasi == RasiName.ARIES
    
    # Aries 4 degrees -> Taurus
    pos = calculate_chart_position(PlanetName.SUN, 4.0, 1.0)
    assert pos.rasi == RasiName.ARIES
    assert pos.navamsa_rasi == RasiName.TAURUS

    # Leo 1 degree -> Aries
    # Leo starts at 120 degrees
    pos = calculate_chart_position(PlanetName.SUN, 121.0, 1.0)
    assert pos.rasi == RasiName.LEO
    assert pos.navamsa_rasi == RasiName.ARIES

    # Virgo 1 degree -> Capricorn
    # Virgo starts at 150 degrees
    pos = calculate_chart_position(PlanetName.SUN, 151.0, 1.0)
    assert pos.rasi == RasiName.VIRGO
    assert pos.navamsa_rasi == RasiName.CAPRICORN
    
    # Gemini 3.5 degrees (Air sign) -> Libra then Scorpio
    # Gemini starts at 60 degrees. 63.5 is in 2nd navamsa
    pos = calculate_chart_position(PlanetName.SUN, 63.5, 1.0)
    assert pos.rasi == RasiName.GEMINI
    assert pos.navamsa_rasi == RasiName.SCORPIO
    
    # Cancer 28 degrees -> Pisces
    # Cancer starts at 90. 28 degrees is in 9th navamsa (26°40' to 30°)
    # Water signs start at Cancer (idx 3). 9th navamsa = 3 + 8 = 11 = Pisces.
    pos = calculate_chart_position(PlanetName.SUN, 118.0, 1.0)
    assert pos.rasi == RasiName.CANCER
    assert pos.navamsa_rasi == RasiName.PISCES
