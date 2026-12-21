from backend.engine.models import BirthData, ChartData
from backend.engine.core import generate_chart
from backend.engine.roles import get_lord_of_house
from backend.engine.astrology import check_aspect
from backend.engine.models import PlanetName

def evaluate_prasna(prasna_chart: ChartData, question_house: int, lang: str = "en") -> dict:
    lagna_num = prasna_chart.ascendant.rasi_num
    lagna_lord = get_lord_of_house(lagna_num, 1)
    karya_lord = get_lord_of_house(lagna_num, question_house)
    
    # Very basic Prasna evaluation based on Moon, Lagna Lord and Karya Lord
    # Check if Lagna lord and Karya lord aspect each other
    lagna_lord_pos = prasna_chart.planets[lagna_lord]
    karya_lord_pos = prasna_chart.planets[karya_lord]
    
    lagna_aspects_karya = check_aspect(lagna_lord_pos, karya_lord_pos.rasi_num)
    karya_aspects_lagna = check_aspect(karya_lord_pos, lagna_lord_pos.rasi_num)
    
    # Determine outcome
    reasons = []
    score = 0
    
    L_LORD = str(lagna_lord)
    K_LORD = str(karya_lord)

    if lang == "en":
        if lagna_aspects_karya or karya_aspects_lagna:
            score += 2
            reasons.append(f"Lagna Lord ({L_LORD}) and Karya Lord ({K_LORD}) aspect each other.")
        else:
            reasons.append(f"No direct aspect between Lagna Lord and Karya Lord.")
    else:
        if lagna_aspects_karya or karya_aspects_lagna:
            score += 2
            reasons.append(f"லக்னாதிபதி ({L_LORD}) மற்றும் காரிய அதிபதி ({K_LORD}) ஒருவரை ஒருவர் பார்க்கிறார்கள்.")
        else:
            reasons.append(f"லக்னாதிபதி மற்றும் காரிய அதிபதி இடையே நேரடி பார்வை இல்லை.")
            
    moon = prasna_chart.planets[PlanetName.MOON]
    if moon.rasi_num == lagna_num or moon.rasi_num == question_house:
        score += 1
        if lang == "en":
            reasons.append("Moon is placed favorably in Lagna or Karya house.")
        else:
            reasons.append("சந்திரன் லக்னம் அல்லது காரிய வீட்டில் சாதகமாக அமைந்துள்ளது.")
        
    # Check benefic aspects on lagna and karya house
    benefics = [PlanetName.JUPITER, PlanetName.VENUS, PlanetName.MERCURY]
    benefics_on_lagna = [p for p in benefics if check_aspect(prasna_chart.planets[p], lagna_num)]
    if benefics_on_lagna:
        score += 1
        if lang == "en":
            reasons.append(f"Benefic aspect on Lagna: {', '.join([b.value for b in benefics_on_lagna])}.")
        else:
            reasons.append(f"லக்னத்தின் மீது சுப கிரக பார்வை: {', '.join([b.value for b in benefics_on_lagna])}.")
        
    if score >= 2:
        outcome = "Yes"
    elif score == 1:
        outcome = "Delayed"
    else:
        outcome = "No-with-conditions"
        
    return {
        "outcome": outcome,
        "reasons": reasons,
        "lagna_lord": lagna_lord,
        "karya_lord": karya_lord
    }
