from backend.engine.models import PlanetName
from backend.engine.ephe_adapter import EpheAdapter
import datetime
import math

def get_transit_positions(date_jd: float) -> dict:
    adapter = EpheAdapter()
    adapter.set_ayanamsa_lahiri()
    
    transits = {}
    for p in [PlanetName.SATURN, PlanetName.JUPITER, PlanetName.RAHU, PlanetName.KETU]:
        lon, _, _ = adapter.get_planet_position(date_jd, p.value)
        transits[p] = {
            "norm_degree": lon,
            "rasi_num": int(math.floor(lon / 30.0)) + 1
        }
    return transits

def check_sade_sati(natal_moon_rasi_num: int, transit_saturn_rasi_num: int) -> bool:
    """
    Sade Sati occurs when transit Saturn is in the 12th, 1st, or 2nd house from natal Moon.
    """
    from backend.engine.arudha import get_house_distance
    dist = get_house_distance(natal_moon_rasi_num, transit_saturn_rasi_num)
    return dist in [12, 1, 2]
