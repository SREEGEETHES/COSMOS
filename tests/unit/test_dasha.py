import pytest
from backend.engine.models import PlanetName
from backend.engine.dasha import calculate_vimshottari

def test_vimshottari_dasha_calculation():
    # Example: Moon in Ashwini (Ketu lord).
    # Degree in nakshatra = 0 (Starts exactly at birth)
    periods = calculate_vimshottari(PlanetName.KETU, 0.0, 2451545.0) # J2000
    
    assert len(periods) == 9
    assert periods[0].lord == PlanetName.KETU
    # MD Ketu = 7 years.
    # Because fraction_passed = 0, duration = 7 years.
    assert abs(periods[0].duration_years - 7.0) < 0.001
    assert periods[1].lord == PlanetName.VENUS
    assert abs(periods[1].duration_years - 20.0) < 0.001
    
    # Sub periods of Ketu
    assert len(periods[0].sub_periods) == 9
    assert periods[0].sub_periods[0].lord == PlanetName.KETU
    # Ketu-Ketu AD years = 7 * 7 / 120 = 49 / 120 = 0.40833
    assert abs(periods[0].sub_periods[0].duration_years - (49.0 / 120.0)) < 0.001
    
    # Pratyantardashas (PD) of Ketu-Ketu
    # Ketu-Ketu-Ketu PD years = (49 / 120) * 7 / 120 = 343 / 14400 = 0.0238
    assert len(periods[0].sub_periods[0].sub_periods) == 9
    assert periods[0].sub_periods[0].sub_periods[0].lord == PlanetName.KETU
    assert abs(periods[0].sub_periods[0].sub_periods[0].duration_years - (343.0 / 14400.0)) < 0.001

def test_vimshottari_dasha_partial_start():
    # Moon in middle of Ashwini (Ketu lord).
    # Nakshatra len = 13.333. Half = 6.666
    periods = calculate_vimshottari(PlanetName.KETU, 360/27.0 / 2.0, 2451545.0)
    
    # Initial MD should be half of 7 = 3.5 years
    assert abs(periods[0].duration_years - 3.5) < 0.001
    
    # The first AD might not be Ketu, as we are 3.5 years into the MD.
    # Ketu MD ADs: Ketu(0.4), Ven(1.16), Sun(0.35), Moon(0.58), Mars(0.4), Rahu(1.05)...
    # Sum: 0.4 + 1.16 + 0.35 + 0.58 + 0.4 + 1.05 = 3.94
    # So 3.5 years falls inside Rahu AD.
    # Therefore, the first AD listed should be Rahu.
    first_ad = periods[0].sub_periods[0]
    assert first_ad.lord == PlanetName.RAHU
    
    # Rahu AD starts at 0.4+1.16+0.35+0.58+0.4 = 2.89 years into the full 7-year MD
    # Rahu AD ends at 3.94 years into the full 7-year MD.
    # The actual MD for this person starts exactly at 3.5 years.
    # So the recorded Rahu AD duration for this person should be 3.94 - 3.5 = 0.44 years.
    # Total Rahu AD is 1.05 years. Remaining is 0.44.
    assert abs(first_ad.duration_years - (3.9416666 - 3.5)) < 0.05

