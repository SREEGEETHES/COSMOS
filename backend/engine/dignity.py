from backend.engine.models import PlanetName, RasiName
from backend.engine.astrology import get_panchadha_maitri, NAISARGIKA_MAITRI

DIGNITY_RULES = {
    PlanetName.SUN: {
        "Exalted": (RasiName.ARIES, 10.0),
        "Moolatrikona": (RasiName.LEO, 0.0, 20.0),
        "Own": [RasiName.LEO],
        "Debilitated": (RasiName.LIBRA, 10.0)
    },
    PlanetName.MOON: {
        "Exalted": (RasiName.TAURUS, 3.0),
        "Moolatrikona": (RasiName.TAURUS, 3.0, 30.0),
        "Own": [RasiName.CANCER],
        "Debilitated": (RasiName.SCORPIO, 3.0)
    },
    PlanetName.MARS: {
        "Exalted": (RasiName.CAPRICORN, 28.0),
        "Moolatrikona": (RasiName.ARIES, 0.0, 12.0),
        "Own": [RasiName.ARIES, RasiName.SCORPIO],
        "Debilitated": (RasiName.CANCER, 28.0)
    },
    PlanetName.MERCURY: {
        "Exalted": (RasiName.VIRGO, 15.0),
        "Moolatrikona": (RasiName.VIRGO, 15.0, 20.0),
        "Own": [RasiName.GEMINI, RasiName.VIRGO],
        "Debilitated": (RasiName.PISCES, 15.0)
    },
    PlanetName.JUPITER: {
        "Exalted": (RasiName.CANCER, 5.0),
        "Moolatrikona": (RasiName.SAGITTARIUS, 0.0, 10.0),
        "Own": [RasiName.SAGITTARIUS, RasiName.PISCES],
        "Debilitated": (RasiName.CAPRICORN, 5.0)
    },
    PlanetName.VENUS: {
        "Exalted": (RasiName.PISCES, 27.0),
        "Moolatrikona": (RasiName.LIBRA, 0.0, 15.0),
        "Own": [RasiName.TAURUS, RasiName.LIBRA],
        "Debilitated": (RasiName.VIRGO, 27.0)
    },
    PlanetName.SATURN: {
        "Exalted": (RasiName.LIBRA, 20.0),
        "Moolatrikona": (RasiName.AQUARIUS, 0.0, 20.0),
        "Own": [RasiName.CAPRICORN, RasiName.AQUARIUS],
        "Debilitated": (RasiName.ARIES, 20.0)
    }
}

def get_dignity(planet: PlanetName, rasi: RasiName, degree_in_rasi: float, panchadha_relationship: str) -> str:
    """Returns the dignity of a planet"""
    if planet not in DIGNITY_RULES:
        return "Neutral" # For Rahu/Ketu, depends on school, let's say neutral for now unless specified
        
    rules = DIGNITY_RULES[planet]
    
    # Exalted
    if rasi == rules["Exalted"][0]:
        return "Exalted"
        
    # Debilitated
    if rasi == rules["Debilitated"][0]:
        return "Debilitated"
        
    # Moolatrikona
    mt_rule = rules.get("Moolatrikona")
    if mt_rule and rasi == mt_rule[0]:
        if mt_rule[1] <= degree_in_rasi <= mt_rule[2]:
            return "Moolatrikona"
            
    # Own
    if rasi in rules["Own"]:
        return "Own"
        
    # Otherwise fallback to relationship with the lord of the sign
    if panchadha_relationship == "Great Friend":
        return "Great Friend"
    elif panchadha_relationship == "Friend":
        return "Friend"
    elif panchadha_relationship == "Neutral":
        return "Neutral"
    elif panchadha_relationship == "Enemy":
        return "Enemy"
    elif panchadha_relationship == "Great Enemy":
        return "Great Enemy"
        
    return "Neutral"
