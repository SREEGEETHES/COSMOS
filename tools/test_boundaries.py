import math
from backend.engine.core import calculate_nakshatra, calculate_chart_position
from backend.engine.models import PlanetName

def calculate_nakshatra_fixed(norm_degree: float):
    nak_len = 360.0 / 27.0
    nak_idx = int((norm_degree / nak_len) + 1e-9)
    degree_in_nak = norm_degree - (nak_idx * nak_len)
    
    # ensure it doesn't drop below 0 due to float precision
    if degree_in_nak < 0:
        degree_in_nak = 0.0
        
    pada = int((degree_in_nak * 108.0 / 360.0) + 1e-9) + 1
    return nak_idx + 1, pada

def test_boundaries():
    boundaries = [
        0.0,
        13.333333333333332,
        13.333333333333334,
        26.666666666666668,
        29.9999999999,
        30.0,
        40.0,
        120.0,
        359.999999,
        360.0
    ]
    
    for b in boundaries:
        # Wrap to 360
        deg = b % 360.0
        nak = calculate_nakshatra(deg)
        nak_fixed_idx, nak_fixed_pada = calculate_nakshatra_fixed(deg)
        pos = calculate_chart_position(PlanetName.SUN, deg, 1.0)
        
        print(f"Deg: {b:10.6f} | Old Nak: {nak.nakshatra_num:2d} Pada: {nak.pada} | New Nak: {nak_fixed_idx:2d} Pada: {nak_fixed_pada} | Rasi: {pos.rasi_num:2d} Navamsa: {pos.navamsa_rasi_num:2d}")

if __name__ == "__main__":
    test_boundaries()