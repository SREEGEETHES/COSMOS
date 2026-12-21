from typing import Dict, List, Tuple
from backend.engine.models import PlanetName, RasiName, ChartPosition

# Relationships table
# BPHS standard Naisargika (Natural) relationships.
# Values: "Friend", "Neutral", "Enemy"
# This needs to be precisely tabulated.
NAISARGIKA_MAITRI = {
    PlanetName.SUN: {
        PlanetName.MOON: "Friend", PlanetName.MARS: "Friend", PlanetName.JUPITER: "Friend",
        PlanetName.MERCURY: "Neutral",
        PlanetName.VENUS: "Enemy", PlanetName.SATURN: "Enemy", PlanetName.RAHU: "Enemy", PlanetName.KETU: "Enemy"
    },
    PlanetName.MOON: {
        PlanetName.SUN: "Friend", PlanetName.MERCURY: "Friend",
        PlanetName.MARS: "Neutral", PlanetName.JUPITER: "Neutral", PlanetName.VENUS: "Neutral", PlanetName.SATURN: "Neutral",
        PlanetName.RAHU: "Enemy", PlanetName.KETU: "Enemy"
    },
    PlanetName.MARS: {
        PlanetName.SUN: "Friend", PlanetName.MOON: "Friend", PlanetName.JUPITER: "Friend",
        PlanetName.VENUS: "Neutral", PlanetName.SATURN: "Neutral",
        PlanetName.MERCURY: "Enemy", PlanetName.RAHU: "Enemy", PlanetName.KETU: "Enemy"
    },
    PlanetName.MERCURY: {
        PlanetName.SUN: "Friend", PlanetName.VENUS: "Friend",
        PlanetName.MARS: "Neutral", PlanetName.JUPITER: "Neutral", PlanetName.SATURN: "Neutral",
        PlanetName.MOON: "Enemy", PlanetName.RAHU: "Neutral", PlanetName.KETU: "Neutral"
    },
    PlanetName.JUPITER: {
        PlanetName.SUN: "Friend", PlanetName.MOON: "Friend", PlanetName.MARS: "Friend",
        PlanetName.SATURN: "Neutral", PlanetName.RAHU: "Neutral", PlanetName.KETU: "Neutral",
        PlanetName.MERCURY: "Enemy", PlanetName.VENUS: "Enemy"
    },
    PlanetName.VENUS: {
        PlanetName.MERCURY: "Friend", PlanetName.SATURN: "Friend",
        PlanetName.MARS: "Neutral", PlanetName.JUPITER: "Neutral", PlanetName.RAHU: "Friend", PlanetName.KETU: "Friend",
        PlanetName.SUN: "Enemy", PlanetName.MOON: "Enemy"
    },
    PlanetName.SATURN: {
        PlanetName.MERCURY: "Friend", PlanetName.VENUS: "Friend", PlanetName.RAHU: "Friend",
        PlanetName.JUPITER: "Neutral", PlanetName.KETU: "Neutral",
        PlanetName.SUN: "Enemy", PlanetName.MOON: "Enemy", PlanetName.MARS: "Enemy"
    },
    # Rahu and Ketu follow different schools, commonly:
    PlanetName.RAHU: {
        PlanetName.VENUS: "Friend", PlanetName.SATURN: "Friend", PlanetName.MERCURY: "Friend",
        PlanetName.JUPITER: "Neutral",
        PlanetName.SUN: "Enemy", PlanetName.MOON: "Enemy", PlanetName.MARS: "Enemy", PlanetName.KETU: "Enemy"
    },
    PlanetName.KETU: {
        PlanetName.MARS: "Friend", PlanetName.VENUS: "Friend", PlanetName.SATURN: "Friend",
        PlanetName.JUPITER: "Neutral", PlanetName.MERCURY: "Neutral",
        PlanetName.SUN: "Enemy", PlanetName.MOON: "Enemy", PlanetName.RAHU: "Enemy"
    },
}

def get_house_distance(from_rasi: int, to_rasi: int) -> int:
    """Returns inclusive house distance (1 to 12)"""
    dist = to_rasi - from_rasi + 1
    if dist <= 0:
        dist += 12
    return dist

def get_tatkalika_maitri(p1_rasi: int, p2_rasi: int) -> str:
    """
    Temporary relationship based on house placement.
    Planets in 2, 3, 4, 10, 11, 12 from each other are temporary friends.
    Otherwise temporary enemies (1, 5, 6, 7, 8, 9).
    """
    dist = get_house_distance(p1_rasi, p2_rasi)
    if dist in [2, 3, 4, 10, 11, 12]:
        return "Friend"
    return "Enemy"

def get_panchadha_maitri(natural: str, temporary: str) -> str:
    """Combine natural and temporary relationships."""
    scores = {"Enemy": -1, "Neutral": 0, "Friend": 1}
    total = scores[natural] + scores[temporary]
    if total == 2: return "Great Friend"
    if total == 1: return "Friend"
    if total == 0: return "Neutral"
    if total == -1: return "Enemy"
    if total == -2: return "Great Enemy"
    return "Neutral"

# Graha Drishti (Aspects)
# Note: Full aspects based on house distance.
# Exact degree orbs are also computed.

ASPECT_RULES = {
    PlanetName.SUN: [7],
    PlanetName.MOON: [7],
    PlanetName.MERCURY: [7],
    PlanetName.VENUS: [7],
    PlanetName.MARS: [4, 7, 8],
    PlanetName.JUPITER: [5, 7, 9],
    PlanetName.SATURN: [3, 7, 10],
    PlanetName.RAHU: [5, 7, 9],
    PlanetName.KETU: [5, 7, 9]
}

def check_aspect(p1: ChartPosition, p2_rasi_num: int) -> bool:
    """Check if p1 aspects the given rasi."""
    if p1.name in [PlanetName.ASCENDANT]: return False
    dist = get_house_distance(p1.rasi_num, p2_rasi_num)
    if p1.name in ASPECT_RULES:
        return dist in ASPECT_RULES[p1.name]
    return False

def calculate_aspect_orb(p1_deg: float, p2_deg: float, aspect_house: int) -> float:
    """
    Calculate orb for a given aspect.
    aspect_house is 1-indexed. The exact aspect angle is (aspect_house - 1) * 30 degrees.
    """
    exact_aspect = (p1_deg + (aspect_house - 1) * 30.0) % 360.0
    
    # Shortest distance between exact_aspect and p2_deg
    diff = abs(exact_aspect - p2_deg)
    if diff > 180:
        diff = 360 - diff
    return diff

def get_panchang(sun_lon: float, moon_lon: float, jd_ut: float, tz_offset: float) -> dict:
    import math
    
    # 1. Weekday
    # JD 0 was Monday at noon. JD 2451545.0 (2000-01-01 12:00 UT) was Saturday.
    jd_local = jd_ut + (tz_offset / 24.0)
    # The day of week changes at midnight local time. 
    # JD + 0.5 shifts to midnight base, then modulo 7.
    day_num = int(math.floor(jd_local + 0.5)) % 7
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday = weekdays[day_num]
    
    # 2. Tithi
    diff = (moon_lon - sun_lon) % 360.0
    tithi_num = int(math.floor(diff / 12.0))
    tithi_names = [
        "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
        "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
        "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima / Amavasya"
    ]
    is_shukla = tithi_num < 15
    phase = "Shukla" if is_shukla else "Krishna"
    idx = tithi_num if is_shukla else tithi_num - 15
    if tithi_num == 14:
        name = "Purnima"
    elif tithi_num == 29:
        name = "Amavasya"
    else:
        name = tithi_names[idx]
    tithi_str = f"{phase} {name}"
    
    # 3. Yoga
    total = (moon_lon + sun_lon) % 360.0
    yoga_num = int(math.floor(total / (13.0 + 1/3.0)))
    yoga_names = [
        "Vishkumbha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
        "Atiganda", "Sukarma", "Dhriti", "Shula", "Ganda",
        "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
        "Siddhi", "Vyatipata", "Variyana", "Parigha", "Shiva",
        "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
        "Indra", "Vaidhriti"
    ]
    yoga_str = yoga_names[yoga_num]
    
    # 4. Karana
    karana_num = int(math.floor(diff / 6.0))
    karana_names = [
        "Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti"
    ]
    fixed_karanas = ["Shakuni", "Chatushpada", "Naga", "Kintughna"]
    if karana_num == 0:
        karana_str = "Kintughna"
    elif karana_num >= 57:
        karana_str = fixed_karanas[karana_num - 57]
    else:
        karana_str = karana_names[(karana_num - 1) % 7]
        
    return {
        "weekday": weekday,
        "tithi": tithi_str,
        "yoga": yoga_str,
        "karana": karana_str
    }

def get_chara_karakas(planets: Dict[PlanetName, ChartPosition], scheme: int = 7) -> Dict[str, PlanetName]:

    """
    Jaimini Chara Karakas.
    Excluded: Ketu, Ascendant. Rahu is included only in the 8-karaka scheme.
    Order by descending degree-in-sign. For Rahu, degree is considered from the end of the sign (30 - degree).
    """
    valid_planets = []
    # Use a set to track planets already added to avoid duplicates if input is inconsistent
    seen_planets = set()
    for p_name, p in planets.items():
        if p_name in [PlanetName.KETU, PlanetName.ASCENDANT]:
            continue
        if scheme == 7 and p_name == PlanetName.RAHU:
            continue
        if p_name in seen_planets:
            continue
        seen_planets.add(p_name)
            
        deg = p.degree_in_rasi
        if p_name == PlanetName.RAHU:
            deg = 30.0 - deg
            
        valid_planets.append((p_name, deg))
        
    # Sort by calculated degree descending
    sorted_p = sorted(valid_planets, key=lambda x: x[1], reverse=True)
    
    if scheme == 8:
        karaka_names = [
            "Atmakaraka", "Amatyakaraka", "Bhratrukaraka",
            "Matrukaraka", "Pitrukaraka", "Putrakaraka", "Gnatikaraka", "Darakaraka"
        ]
    else:
        karaka_names = [
            "Atmakaraka", "Amatyakaraka", "Bhratrukaraka",
            "Matrukaraka", "Putrakaraka", "Gnatikaraka", "Darakaraka"
        ]
    
    return {karaka_names[i]: sorted_p[i][0] for i in range(len(sorted_p))}

