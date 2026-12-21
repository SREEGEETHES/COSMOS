import json
import swisseph as swe

def generate_fallback():
    # 2000-01-01 12:00:00 UTC
    jd = swe.julday(2000, 1, 1, 12.0)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    
    planets = {
        "Sun": swe.SUN,
        "Moon": swe.MOON,
        "Mars": swe.MARS,
        "Mercury": swe.MERCURY,
        "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS,
        "Saturn": swe.SATURN,
    }
    
    res = {
        "input": {
            "name": "Fallback Golden",
            "year": 2000,
            "month": 1,
            "day": 1,
            "hour": 12,
            "minute": 0,
            "lat": 0,
            "lon": 0,
            "tz_str": "UTC"
        },
        "planets": {}
    }
    
    for name, p_id in planets.items():
        pos, ret = swe.calc_ut(jd, p_id, swe.FLG_SIDEREAL | swe.FLG_SWIEPH)
        res["planets"][name] = pos[0] # longitude
        
    # Ascendant
    cusps, ascmc = swe.houses(jd, 0.0, 0.0, b'W')
    res["planets"]["Ascendant"] = ascmc[0]
    
    with open("tests/fixtures/golden/fallback_sample.json", "w") as f:
        json.dump(res, f, indent=2)

if __name__ == "__main__":
    generate_fallback()
