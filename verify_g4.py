import swisseph as swe
import datetime
from backend.engine.ephe_adapter import EpheAdapter

def test_sanity():
    # 2000-01-01 12:00 UT
    year, month, day = 2000, 1, 1
    hour = 12.0
    
    jd = swe.julday(year, month, day, hour)
    print(f"Julian Day: {jd}")
    
    # Tropical Sun
    res, ret = swe.calc_ut(jd, swe.SUN)
    tropical_sun = res[0]
    print(f"Tropical Sun: {tropical_sun}")
    
    # Lahiri Ayanamsa
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    ayanamsa = swe.get_ayanamsa_ut(jd)
    print(f"Lahiri Ayanamsa: {ayanamsa}")
    
    # Sidereal Sun
    sidereal_sun = (tropical_sun - ayanamsa) % 360
    print(f"Sidereal Sun: {sidereal_sun}")
    
    # Assertions from G4
    # G4 Sanity: 2000-01-01 12:00 UT, tropical Sun ~280.37°, Lahiri ayanamsa ~23.86°, sidereal Sun ~256.5°
    assert abs(tropical_sun - 280.37) < 0.1
    assert abs(ayanamsa - 23.86) < 0.1
    assert abs(sidereal_sun - 256.5) < 0.1
    print("G4 Sanity check passed!")

if __name__ == "__main__":
    test_sanity()
