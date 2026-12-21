from backend.engine.models import PlanetName
from typing import List, Dict

STHIRA_KARAKAS = {
    PlanetName.SUN: "Father, Soul",
    PlanetName.MOON: "Mother, Mind",
    PlanetName.MARS: "Younger Siblings, Courage, Property",
    PlanetName.MERCURY: "Maternal Uncle, Speech, Intellect",
    PlanetName.JUPITER: "Children, Wealth, Guru, Husband",
    PlanetName.VENUS: "Wife, Romance, Vehicles, Luxuries",
    PlanetName.SATURN: "Elder Siblings, Longevity, Sorrows, Servants"
}

BHAVA_KARAKAS = {
    1: [PlanetName.SUN],
    2: [PlanetName.JUPITER],
    3: [PlanetName.MARS],
    4: [PlanetName.MOON, PlanetName.MERCURY],
    5: [PlanetName.JUPITER],
    6: [PlanetName.MARS, PlanetName.SATURN],
    7: [PlanetName.VENUS],
    8: [PlanetName.SATURN],
    9: [PlanetName.SUN, PlanetName.JUPITER],
    10: [PlanetName.SUN, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.SATURN],
    11: [PlanetName.JUPITER],
    12: [PlanetName.SATURN]
}

def get_sthira_karakas() -> Dict[PlanetName, str]:
    return STHIRA_KARAKAS
    
def get_bhava_karakas(house: int) -> List[PlanetName]:
    return BHAVA_KARAKAS.get(house, [])
