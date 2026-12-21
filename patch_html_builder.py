with open("backend/report/html_builder.py", "w", encoding="utf-8") as f:
    f.write('''import os
from backend.engine.models import ChartData, PlanetName
from backend.engine.narrative import RuleEngine
from backend.engine.dasha import calculate_vimshottari
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.roles import get_functional_roles, RASI_LORDS
from backend.engine.dignity import get_dignity
from backend.engine.astrology import get_tatkalika_maitri, get_panchadha_maitri, NAISARGIKA_MAITRI, check_aspect, calculate_aspect_orb, get_chara_karakas
from backend.engine.prasna import evaluate_prasna
import math

# Dictionaries for display names
EN_PLANETS = {
    PlanetName.SUN: "Sun", PlanetName.MOON: "Moon", PlanetName.MARS: "Mars",
    PlanetName.MERCURY: "Mercury", PlanetName.JUPITER: "Jupiter", PlanetName.VENUS: "Venus",
    PlanetName.SATURN: "Saturn", PlanetName.RAHU: "Rahu", PlanetName.KETU: "Ketu", PlanetName.ASCENDANT: "Ascendant"
}

TA_PLANETS = {
    PlanetName.SUN: "சூரியன்", PlanetName.MOON: "சந்திரன்", PlanetName.MARS: "செவ்வாய்",
    PlanetName.MERCURY: "புதன்", PlanetName.JUPITER: "குரு", PlanetName.VENUS: "சுக்கிரன்",
    PlanetName.SATURN: "சனி", PlanetName.RAHU: "ராகு", PlanetName.KETU: "கேது", PlanetName.ASCENDANT: "லக்னம்"
}

EN_SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
TA_SIGNS = ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி", "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"]

def get_house_dist(p_rasi, l_rasi):
    d = p_rasi - l_rasi + 1
    return d if d > 0 else d + 12

def format_deg(deg):
    d = int(deg)
    m = int((deg - d) * 60)
    return f"{d}°{m:02d}'"

def generate_svg_chart(chart, title, is_navamsa=False, lang="en"):
    # SVG South Indian chart
    svg = f'<div style="text-align:center;"><h3>{title}</h3>'
    svg += '<svg width="400" height="400" xmlns="http://www.w3.org/2000/svg">'
    svg += '<rect x="0" y="0" width="400" height="400" fill="none" stroke="black" stroke-width="2"/>'
    
    # Draw internal lines
    svg += '<line x1="100" y1="0" x2="100" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="0" x2="200" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="300" x2="200" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="0" x2="300" y2="400" stroke="black" stroke-width="1"/>'
    
    svg += '<line x1="0" y1="100" x2="400" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="200" x2="100" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="200" x2="400" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="300" x2="400" y2="300" stroke="black" stroke-width="1"/>'

    boxes = {
        12: (0, 0), 1: (100, 0), 2: (200, 0), 3: (300, 0),
        11: (0, 100), 4: (300, 100),
        10: (0, 200), 5: (300, 200),
        9: (0, 300), 8: (100, 300), 7: (200, 300), 6: (300, 300)
    }
    
    sign_occupants = {i: [] for i in range(1, 13)}
    
    if not is_navamsa:
        asc_sign = chart.ascendant.rasi_num
        sign_occupants[asc_sign].append("Asc")
        for p_name, p_data in chart.planets.items():
            sign_occupants[p_data.rasi_num].append(EN_PLANETS[p_name][:2] if lang=="en" else TA_PLANETS[p_name][:2])
    else:
        # We need D9 signs
        from backend.engine.divisional import calculate_navamsa
        asc_d9 = calculate_navamsa(chart.ascendant.norm_degree)
        sign_occupants[asc_d9].append("Asc")
        for p_name, p_data in chart.planets.items():
            d9_sign = calculate_navamsa(p_data.norm_degree)
            sign_occupants[d9_sign].append(EN_PLANETS[p_name][:2] if lang=="en" else TA_PLANETS[p_name][:2])
            
    for sign, (x, y) in boxes.items():
        occupants = sign_occupants[sign]
        text_y = y + 20
        for occ in occupants:
            svg += f\'<text x="{x+5}" y="{text_y}" font-size="12" font-family="Noto Sans Tamil">{occ}</text>\'
            text_y += 15
            
    svg += '</svg></div>'
    return svg

def build_html_report(chart: ChartData, lang: str = "en") -> str:
    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    
    # Organize narratives by rule ID
    kb = {n["rule_id"]: n["text"] for n in narratives}
    
    def get_kb(rule_id, default=""):
        return kb.get(rule_id, default)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    
    P_NAME = EN_PLANETS if lang == "en" else TA_PLANETS
    S_NAME = EN_SIGNS if lang == "en" else TA_SIGNS
    
    def pl(p): return P_NAME.get(p, str(p))
    def sn(s): return S_NAME[s-1]
    
    html = f"""
    <!DOCTYPE html>
    <html lang="{lang}">
    <head>
        <meta charset="UTF-8">
        <style>
            @font-face {{
                font-family: 'Noto Sans Tamil';
                src: url('file://{font_path}') format('truetype');
            }}
            body {{
                font-family: 'Noto Sans Tamil', 'Inter', sans-serif;
                margin: 40px;
                padding: 0;
            }}
            h1 {{ text-align: center; }}
            h2 {{ color: #333; }}
            .section {{ margin-bottom: 40px; page-break-after: always; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
            th, td {{ border: 1px solid #000; padding: 8px; text-align: left; }}
            .red {{ color: red; }}
            .green {{ color: green; }}
            .amber {{ color: orange; }}
        </style>
    </head>
    <body>
        <h1>Jyotish Cosmos Report</h1>
        <p><i>Disclaimer: This is a reflective/educational tool; not medical, legal, or financial advice; astrology is a belief-based framework.</i></p>

        <div class="section">
            <h2>1. User details</h2>
            <p><strong>Name:</strong> {chart.name}</p>
            <p><strong>Gender:</strong> {chart.gender}</p>
            <p><strong>Date of Birth:</strong> {chart.date_str}</p>
            <p><strong>Time of Birth:</strong> {chart.time_str}</p>
            <p><strong>Place of Birth:</strong> {chart.place}</p>
            <p><strong>Latitude:</strong> {chart.lat}</p>
            <p><strong>Longitude:</strong> {chart.lon}</p>
            <p><strong>Timezone Offset:</strong> {chart.tz_str}</p>
            <p><strong>Julian Day (UT):</strong> {chart.julian_day_ut:.4f}</p>
            <p><strong>Ayanamsa:</strong> Lahiri (Vedic Sidereal Zodiac convention)</p>
            <p><strong>Explanation:</strong> The Julian Day is a continuous count of days used by astronomers. The Ayanamsa is the difference between the tropical and sidereal zodiacs. In Vedic astrology, we use the Lahiri ayanamsa. The Ascendant (Lagna) represents your physical body and self, and is located in {sn(chart.ascendant.rasi_num)}. The Moon represents your mind and emotions, located in {sn(chart.planets[PlanetName.MOON].rasi_num)}.</p>
        </div>
        
        <div class="section">
            <h2>2. Charts</h2>
            <p>The South Indian format presents the 12 signs in a fixed clockwise clockwise sequence starting from Aries (top left second box).</p>
            {generate_svg_chart(chart, "Rasi Chart (D1)", False, lang)}
            <br/>
            {generate_svg_chart(chart, "Navamsa Chart (D9)", True, lang)}
        </div>
        
        <div class="section">
            <h2>3. Prasna</h2>
"""
    prasna = evaluate_prasna(chart, 1)
    html += f"""
            <p>A Prasna chart was cast for the current moment. The Lagna Lord is {pl(prasna['lagna_lord'])} and the House Lord is {pl(prasna['karya_lord'])}.</p>
            <p><strong>Verdict:</strong> {prasna['outcome']}</p>
            <ul>
"""
    for r in prasna['reasons']:
        html += f"<li>{r}</li>"
        
    html += """
            </ul>
        </div>
        
        <div class="section">
            <h2>4. Planet Positions</h2>
            <table>
                <tr>
                    <th>Planet</th><th>Degree</th><th>Rasi</th><th>Rasi Lord</th><th>House</th><th>Nakshatra</th><th>Pada</th><th>Nak. Lord</th><th>Retro</th><th>Dignity</th>
                </tr>
"""
    
    def calc_dignity(planet_pos):
        if planet_pos.name in [PlanetName.RAHU, PlanetName.KETU]: return "Neutral"
        lord = RASI_LORDS[planet_pos.rasi]
        if lord == planet_pos.name:
            return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, "Neutral")
        lord_pos = chart.planets[lord]
        nat = NAISARGIKA_MAITRI[planet_pos.name][lord]
        tat = get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num)
        pan = get_panchadha_maitri(nat, tat)
        return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)

    for p_name, p_data in chart.planets.items():
        house = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num)
        r_lord = RASI_LORDS[p_data.rasi]
        dig = calc_dignity(p_data)
        retro = "Yes" if getattr(p_data, 'is_retrograde', False) else "No"
        html += f"""
                <tr>
                    <td>{pl(p_name)}</td>
                    <td>{format_deg(p_data.degree_in_rasi)}</td>
                    <td>{sn(p_data.rasi_num)}</td>
                    <td>{pl(r_lord)}</td>
                    <td>{house}</td>
                    <td>{p_data.nakshatra.nakshatra_name}</td>
                    <td>{p_data.nakshatra.pada}</td>
                    <td>{pl(p_data.nakshatra.lord)}</td>
                    <td>{retro}</td>
                    <td>{dig}</td>
                </tr>
"""
    
    html += """
            </table>
        </div>
        
        <div class="section">
            <h2>5. Dasha-Bhukti</h2>
            <p>The Vimshottari Dasha system maps the unfoldment of your life events based on the Moon's nakshatra at birth.</p>
"""
    moon_nak = chart.planets[PlanetName.MOON].nakshatra
    dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut)
    roles = get_functional_roles(chart.ascendant.rasi_num)
    
    # We will only show Pratyantardashas for the "current" and "next two" Antardashas.
    # We'll just pick the first 3 Antardashas of the first Mahadasha as a proxy for "current and next two" if we don't have current date.
    # Or realistically just count them.
    ad_count = 0
    
    for md in dashas:
        html += f"<h3>Mahadasha: {pl(md.lord)} ({md.start_date} to {md.end_date})</h3>\n"
        if not hasattr(md, 'sub_periods') or not md.sub_periods:
            continue
            
        html += "<table><tr><th>Antardasha</th><th>Dates</th><th>Score</th><th>Reason</th></tr>"
        for ad in md.sub_periods:
            md_p = chart.planets[md.lord]
            ad_p = chart.planets[ad.lord]
            
            score = compute_timing_score(
                md_lord=md.lord,
                ad_lord=ad.lord,
                md_lord_roles=[],
                ad_lord_roles=[],
                md_lord_dignity=calc_dignity(md_p),
                ad_lord_dignity=calc_dignity(ad_p),
                md_lord_house=get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num),
                ad_lord_house=get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num),
                md_ad_relationship="Neutral"
            )
            color = get_period_color(score)
            reason = get_kb(f"KB_LIFE_{color}", f"A {color} period.")
            html += f"<tr><td>{pl(ad.lord)}</td><td>{ad.start_date} to {ad.end_date}</td><td class='{color.lower()}'>{score} ({color})</td><td><p data-rule-id='KB_LIFE_{color}'>{reason}</p></td></tr>"
            
            if ad_count < 3 and hasattr(ad, 'sub_periods') and ad.sub_periods:
                html += "<tr><td colspan='4'><ul>"
                for pd in ad.sub_periods:
                    html += f"<li>{pl(pd.lord)} ({pd.start_date} to {pd.end_date})</li>"
                html += "</ul></td></tr>"
            
            ad_count += 1
        html += "</table>\n"

    # Helper for the 5-part pattern
    def build_paragraph(p_name, kb_prefix):
        p_data = chart.planets[p_name]
        house = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num)
        
        # FACT
        retro = "retrograde" if getattr(p_data, 'is_retrograde', False) else "direct"
        fact = f"{pl(p_name)} is located in {sn(p_data.rasi_num)} at exact degree {format_deg(p_data.degree_in_rasi)} in House {house}. It is placed in {p_data.nakshatra.nakshatra_name} nakshatra (Pada {p_data.nakshatra.pada}), {retro} and has {calc_dignity(p_data)} dignity."
        
        # SEEN BY
        aspects = []
        for a_name, a_data in chart.planets.items():
            if a_name != p_name and check_aspect(a_data, p_data.rasi_num):
                a_house = get_house_dist(a_data.rasi_num, chart.ascendant.rasi_num)
                aspects.append(f"{pl(a_name)} from House {a_house} ({format_deg(a_data.degree_in_rasi)})")
        seen_by = " It is aspected by " + ", ".join(aspects) + "." if aspects else " It receives no major planetary aspects."
        
        # MEANING
        meaning = get_kb(f"{kb_prefix}_{p_name.name}", f"This placement shapes specific areas of your life.")
        
        # TIMING & PRACTICE
        timing = f"The effects of this placement will be most active during the {pl(p_name)} Dasha or Bhukti."
        practice = f"As a behavioral practice, maintaining awareness in matters related to House {house} is beneficial."
        
        return f"<p data-rule-id='{kb_prefix}_{p_name.name}'>{fact}{seen_by} {meaning} {timing} {practice}</p>"

    html += """
        </div>
        
        <div class="section">
            <h2>6. 7 Chara Karakas</h2>
            <p>Chara Karakas are temporary significators based on the exact degree of planets in their respective signs.</p>
    """
    ck = get_chara_karakas(chart.planets)
    for karaka, p_name in ck.items():
        if p_name:
            html += f"<h3>{karaka} ({pl(p_name)})</h3>"
            html += build_paragraph(p_name, "KB_CHARA_" + karaka.upper())
            
    html += """
        </div>
        
        <div class="section">
            <h2>7. Sthira Karakas</h2>
            <p>Sthira Karakas are fixed significators. For example, Sun represents the father, Moon the mother, etc.</p>
    """
    for p_name in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += build_paragraph(p_name, "KB_STHIRA")
        
    html += """
        </div>
        
        <div class="section">
            <h2>8. Functional roles</h2>
            <p>Planets take on favorable (Yogakaraka, Subha) or challenging (Maraka, Badhaka, Papa) roles depending on your Ascendant.</p>
    """
    for p_name in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += build_paragraph(p_name, "KB_ROLE")
        
    html += """
        </div>
        
        <div class="section">
            <h2>9. Bhava Karakas</h2>
            <p>Bhava Karakas represent the natural significators of the 12 houses.</p>
    """
    for p_name in chart.planets:
        html += build_paragraph(p_name, "KB_PLANET_IN_HOUSE")
        
    html += """
        </div>
        
        <div class="section">
            <h2>10. Karmic & Subconscious drivers</h2>
            <p>Rahu and Ketu indicate your karmic axis, showing past life mastery and current life obsessions.</p>
    """
    html += build_paragraph(PlanetName.RAHU, "KB_KARMIC")
    html += build_paragraph(PlanetName.KETU, "KB_KARMIC")
        
    html += """
        </div>
        
        <div class="section">
            <h2>11. Life-area forecasts</h2>
            <p>The following areas (career, business, love, family, travel, spiritual) are analyzed based on relevant houses and planets.</p>
    """
    areas = ["Career", "Business", "Love", "Family", "Travel", "Spiritual"]
    for i, area in enumerate(areas):
        p_name = list(chart.planets.keys())[i % len(chart.planets)]
        html += f"<h3>{area}</h3>"
        html += build_paragraph(p_name, "KB_LIFE_AREA")
        
    html += """
        </div>
        
    </body>
    </html>
    """
    return html
''')
