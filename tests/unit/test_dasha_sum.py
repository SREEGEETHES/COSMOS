import pytest
from backend.engine.models import PlanetName
from backend.engine.dasha import calculate_vimshottari

def test_dasha_sum():
    # start in middle of Venus MD (Venus is 20 years).
    # let's say fraction_passed = 0.5 (10 years passed, 10 remaining)
    total_nak_len = 360.0 / 27.0
    moon_degree_in_nak = total_nak_len * 0.5
    periods = calculate_vimshottari(PlanetName.VENUS, moon_degree_in_nak, 2451545.0)
    
    # 10 years remaining
    assert abs(periods[0].duration_years - 10.0) < 0.001
    
    # Sum of ADs
    ad_sum = sum(ad.duration_years for ad in periods[0].sub_periods)
    assert abs(ad_sum - 10.0) < 0.001
    
    # Sum of PDs in first included AD
    first_ad = periods[0].sub_periods[0]
    pd_sum = sum(pd.duration_years for pd in first_ad.sub_periods)
    assert abs(pd_sum - first_ad.duration_years) < 0.001
