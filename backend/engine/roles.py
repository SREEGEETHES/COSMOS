from backend.engine.models import RasiName, PlanetName

# Sign types
MOVABLE_SIGNS = [RasiName.ARIES, RasiName.CANCER, RasiName.LIBRA, RasiName.CAPRICORN]
FIXED_SIGNS = [RasiName.TAURUS, RasiName.LEO, RasiName.SCORPIO, RasiName.AQUARIUS]
DUAL_SIGNS = [RasiName.GEMINI, RasiName.VIRGO, RasiName.SAGITTARIUS, RasiName.PISCES]

# Rasi Lords
RASI_LORDS = {
    RasiName.ARIES: PlanetName.MARS,
    RasiName.TAURUS: PlanetName.VENUS,
    RasiName.GEMINI: PlanetName.MERCURY,
    RasiName.CANCER: PlanetName.MOON,
    RasiName.LEO: PlanetName.SUN,
    RasiName.VIRGO: PlanetName.MERCURY,
    RasiName.LIBRA: PlanetName.VENUS,
    RasiName.SCORPIO: PlanetName.MARS,
    RasiName.SAGITTARIUS: PlanetName.JUPITER,
    RasiName.CAPRICORN: PlanetName.SATURN,
    RasiName.AQUARIUS: PlanetName.SATURN,
    RasiName.PISCES: PlanetName.JUPITER
}

def get_badhaka_house(lagna_rasi: RasiName) -> int:
    if lagna_rasi in MOVABLE_SIGNS:
        return 11
    elif lagna_rasi in FIXED_SIGNS:
        return 9
    else:
        return 7

def get_house_sign(lagna_rasi_num: int, house_num: int) -> int:
    """Returns the rasi number (1-12) for a given house (1-12) based on lagna"""
    rasi = lagna_rasi_num + house_num - 1
    if rasi > 12:
        rasi -= 12
    return rasi
    
def get_lord_of_house(lagna_rasi_num: int, house_num: int) -> PlanetName:
    from backend.engine.core import RASI_NAMES
    sign_num = get_house_sign(lagna_rasi_num, house_num)
    return RASI_LORDS[RASI_NAMES[sign_num - 1]]

def get_functional_roles(lagna_rasi_num: int) -> dict:
    from backend.engine.core import RASI_NAMES
    lagna_rasi = RASI_NAMES[lagna_rasi_num - 1]
    
    # Kendras: 1, 4, 7, 10
    # Trikonas: 1, 5, 9
    # Yogakaraka: Lord of a Kendra AND a Trikona simultaneously
    
    lords_by_house = {h: get_lord_of_house(lagna_rasi_num, h) for h in range(1, 13)}
    
    kendras = [1, 4, 7, 10]
    trikonas = [1, 5, 9]
    
    yogakarakas = set()
    for p in RASI_LORDS.values():
        h_owned = [h for h, lord in lords_by_house.items() if lord == p]
        has_kendra = any(h in kendras for h in h_owned)
        has_trikona = any(h in trikonas for h in h_owned)
        if has_kendra and has_trikona and p != lords_by_house[1]: # usually Lagna lord is not called Yogakaraka exclusively, but can be
            # Actually standard rule: A planet that owns a kendra and a trikona (e.g. Saturn for Taurus lagna owns 9 and 10).
            # If a planet owns 1st it is technically both, but "Yogakaraka" specifically refers to owning ANOTHER kendra and trikona.
            if len(h_owned) == 2 or (len(h_owned) == 1 and h_owned[0] == 1):
                yogakarakas.add(p)

    # Marakas: 2nd and 7th lords
    marakas = {lords_by_house[2], lords_by_house[7]}
    
    # Badhaka
    badhaka_house = get_badhaka_house(lagna_rasi)
    badhakesh = lords_by_house[badhaka_house]
    
    return {
        "Yogakarakas": list(yogakarakas),
        "Marakas": list(marakas),
        "BadhakaHouse": badhaka_house,
        "Badhakesh": badhakesh
    }
