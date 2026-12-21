from backend.engine.models import BirthData, ChartData
from backend.engine.roles import get_lord_of_house
from backend.engine.astrology import check_aspect
from backend.engine.models import PlanetName

def evaluate_prasna(prasna_chart: ChartData, question_house: int, lang: str = "en") -> dict:
    lagna_num = prasna_chart.ascendant.rasi_num
    lagna_lord = get_lord_of_house(lagna_num, 1)
    karya_lord = get_lord_of_house(lagna_num, question_house)
    
    lagna_lord_pos = prasna_chart.planets[lagna_lord]
    karya_lord_pos = prasna_chart.planets[karya_lord]
    
    lagna_aspects_karya = check_aspect(lagna_lord_pos, karya_lord_pos.rasi_num)
    karya_aspects_lagna = check_aspect(karya_lord_pos, lagna_lord_pos.rasi_num)
    
    reasons = []
    score = 0
    
    # We should have a way to translate planet names here or return keys
    # For now, let's assume we handle it in the caller or use basic labels
    
    if lang == "en":
        if lagna_aspects_karya or karya_aspects_lagna:
            score += 2
            reasons.append("Lagna Lord and Karya Lord aspect each other, indicating a strong connection for the question.")
        else:
            reasons.append("No direct aspect between Lagna Lord and Karya Lord, suggesting some effort is required.")
    else:
        if lagna_aspects_karya or karya_aspects_lagna:
            score += 2
            reasons.append("லக்னாதிபதியும் காரிய அதிபதியும் ஒருவரை ஒருவர் பார்க்கிறார்கள், இது கேள்விக்கு வலுவான தொடர்பைக் குறிக்கிறது.")
        else:
            reasons.append("லக்னாதிபதி மற்றும் காரிய அதிபதி இடையே நேரடி பார்வை இல்லை, இது முயற்சி தேவை என்பதை உணர்த்துகிறது.")
            
    moon = prasna_chart.planets[PlanetName.MOON]
    if moon.rasi_num == lagna_num or moon.rasi_num == question_house:
        score += 1
        if lang == "en":
            reasons.append(f"Moon is placed in House {1 if moon.rasi_num == lagna_num else question_house}, which is favorable.")
        else:
            reasons.append(f"சந்திரன் சாதகமாக {1 if moon.rasi_num == lagna_num else question_house}-ம் வீட்டில் அமைந்துள்ளது.")
            
    # Benific aspects
    benefics = [PlanetName.JUPITER, PlanetName.VENUS, PlanetName.MERCURY]
    for b in benefics:
        if check_aspect(prasna_chart.planets[b], lagna_num):
            score += 1
            if lang == "en":
                reasons.append(f"Benefic planet aspecting Lagna.")
            else:
                reasons.append("லக்னத்தின் மீது சுப கிரக பார்வை உள்ளது.")
            break
            
    # Gulika (simplified check - if Gulika in Lagna or Karya house it's usually negative)
    # We haven't fully implemented Gulika in ChartData yet, but we can add a check once available.
    
    if score >= 2:
        outcome = "Yes" if lang == "en" else "ஆம்"
    elif score == 1:
        outcome = "Delayed" if lang == "en" else "தாமதமாகும்"
    else:
        outcome = "No-with-conditions" if lang == "en" else "இல்லை (நிபந்தனைகளுக்கு உட்பட்டது)"
        
    return {
        "outcome": outcome,
        "reasons": reasons,
        "lagna_lord": lagna_lord,
        "karya_lord": karya_lord
    }
