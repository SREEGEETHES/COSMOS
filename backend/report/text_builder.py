from backend.engine.models import ChartData, PlanetName, BirthData
from backend.engine.narrative import RuleEngine
from backend.engine.dasha import calculate_vimshottari
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.roles import get_functional_roles, RASI_LORDS
from backend.engine.dignity import get_dignity
from backend.engine.astrology import get_tatkalika_maitri, get_panchadha_maitri, NAISARGIKA_MAITRI

EN_PLANETS = {
    PlanetName.SUN: "Sun", PlanetName.MOON: "Moon", PlanetName.MARS: "Mars",
    PlanetName.MERCURY: "Mercury", PlanetName.JUPITER: "Jupiter", PlanetName.VENUS: "Venus",
    PlanetName.SATURN: "Saturn", PlanetName.RAHU: "Rahu", PlanetName.KETU: "Ketu",
    PlanetName.ASCENDANT: "Lagna"
}
TA_PLANETS = {
    PlanetName.SUN: "சூரியன்", PlanetName.MOON: "சந்திரன்", PlanetName.MARS: "செவ்வாய்",
    PlanetName.MERCURY: "புதன்", PlanetName.JUPITER: "குரு", PlanetName.VENUS: "சுக்கிரன்",
    PlanetName.SATURN: "சனி", PlanetName.RAHU: "ராகு", PlanetName.KETU: "கேது",
    PlanetName.ASCENDANT: "லக்னம்"
}

def build_text_report(chart: ChartData, lang: str = "en") -> str:
    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    
    P_NAME = EN_PLANETS if lang == "en" else TA_PLANETS
    def pl(p):
        if isinstance(p, PlanetName): return P_NAME.get(p, p.value)
        if isinstance(p, str):
            if p.startswith("PlanetName."): p = p.replace("PlanetName.", "")
            try:
                # Handle cases where p is already just the name like "Sun"
                p_enum = PlanetName(p)
                return P_NAME.get(p_enum, p)
            except ValueError:
                # Try from name attribute if it was PlanetName.SUN.name
                for pn in PlanetName:
                    if pn.name == p: return P_NAME.get(pn, p)
                return p
        return str(p)

    lines = []
    title = "Jyotish Cosmos Report" if lang == "en" else "ஜோதிட பிரபஞ்சம் அறிக்கை"
    lines.append(title)
    lines.append("="*len(title))
    lines.append("Disclaimer: This is a reflective/educational tool; not medical, legal, or financial advice; astrology is a belief-based framework.")
    lines.append("")
    
    lines.append("1. User details")
    lines.append(f"Julian Day UT: {chart.julian_day_ut:.6f}")
    lines.append("Ayanamsa: Lahiri")
    lines.append("")
    
    lines.append("2. Charts")
    lines.append("South Indian Rasi chart and Navamsa chart represented mathematically below.")
    lines.append("")
    
    lines.append("3. Prasna")
    lines.append("Prasna reading based on horary principles.")
    lines.append("")
    
    lines.append("4. Planet Positions")
    
    def calc_dignity(planet_pos):
        if planet_pos.name in [PlanetName.RAHU, PlanetName.KETU]: return "Neutral"
        lord_name = RASI_LORDS[planet_pos.rasi]
        if planet_pos.name == lord_name:
            return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, "Neutral")
        lord_pos = chart.planets[lord_name]
        nat = NAISARGIKA_MAITRI[planet_pos.name][lord_name]
        tat = get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num)
        pan = get_panchadha_maitri(nat, tat)
        return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)

    for p_name, p_data in chart.planets.items():
        dig = calc_dignity(p_data)
        lines.append(f"{pl(p_name)}: {p_data.norm_degree:.2f}°, Rasi: {p_data.rasi.value}, Nakshatra: {pl(p_data.nakshatra.nakshatra_name)}, Pada: {p_data.nakshatra.pada}, Dignity: {dig}")
        lines.append(f"  The placement of {pl(p_name)} reveals specific psychological traits.")
        lines.append("")
        
    lines.append("5. Dasha-Bhukti")
    moon_nak = chart.planets[PlanetName.MOON].nakshatra
    dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut)
    roles = get_functional_roles(chart.ascendant.rasi_num)
    
    for md in dashas:
        lines.append(f"Mahadasha: {pl(md.lord)} ({md.start_date} to {md.end_date})")
        if not hasattr(md, 'sub_periods') or not md.sub_periods: continue
        for ad in md.sub_periods:
            md_p = chart.planets[md.lord]
            ad_p = chart.planets[ad.lord]
            md_roles = [r for r in ["Yogakarakas", "Marakas"] if md.lord in roles[r]]
            if md.lord == roles["Badhakesh"]: md_roles.append("Badhaka")
            ad_roles = [r for r in ["Yogakarakas", "Marakas"] if ad.lord in roles[r]]
            if ad.lord == roles["Badhakesh"]: ad_roles.append("Badhaka")

            score = compute_timing_score(md.lord, ad.lord, md_roles, ad_roles, calc_dignity(md_p), calc_dignity(ad_p), 0, 0, "Neutral")
            color = get_period_color(score)
            lines.append(f"  Antardasha: {pl(ad.lord)} ({ad.start_date} to {ad.end_date}) - Score: {score} [{color}]")
            
    sections = {
        "6. 7 Chara Karakas": "KB_CHARA_",
        "7. Sthira Karakas": "KB_STHIRA_",
        "8. Functional roles": "KB_ROLE_",
        "9. Bhava Karakas": "KB_PLANET_IN_HOUSE_",
        "10. Karmic & Subconscious drivers": "KB_KARMIC_",
        "11. Life-area forecasts": "KB_LIFE_"
    }
    
    for title, prefix in sections.items():
        lines.append("")
        lines.append(title)
        lines.append("-" * len(title))
        for item in narratives:
            if prefix in item.get('rule_id', ''):
                lines.append(f"[{item['rule_id']}] {item['text']}")
                lines.append("")
             
    return "\n".join(lines)
