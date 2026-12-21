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

def get_chara_karakas(planets: Dict[PlanetName, ChartPosition]) -> Dict[str, PlanetName]:
    """
    Jaimini 7 Chara Karakas.
    Excluded: Rahu, Ketu, Ascendant.
    Order by descending degree-in-sign.
    """
    valid_planets = [
        p for p in planets.values() 
        if p.name not in [PlanetName.RAHU, PlanetName.KETU, PlanetName.ASCENDANT]
    ]
    # Sort by degree in rasi descending
    sorted_p = sorted(valid_planets, key=lambda p: p.degree_in_rasi, reverse=True)
    
    karaka_names = [
        "Atmakaraka", "Amatyakaraka", "Bhratrukaraka",
        "Matrukaraka", "Putrakaraka", "Gnatikaraka", "Darakaraka"
    ]
    
    return {karaka_names[i]: sorted_p[i].name for i in range(len(sorted_p))}

