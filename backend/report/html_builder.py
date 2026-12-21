import os
from backend.engine.models import ChartData, PlanetName
from backend.engine.narrative import RuleEngine
from backend.engine.dasha import calculate_vimshottari
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.roles import get_functional_roles, RASI_LORDS, get_house_sign
from backend.engine.dignity import get_dignity
from backend.engine.astrology import get_tatkalika_maitri, get_panchadha_maitri, NAISARGIKA_MAITRI, check_aspect, calculate_aspect_orb, get_chara_karakas
from backend.engine.prasna import evaluate_prasna
import math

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
    svg = f'<div style="page-break-inside: avoid; text-align:center; margin-top: 20px;"><h3>{title}</h3>'
    svg += '<svg width="500" height="500" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" style="max-width: 100%; height: auto;">'
    svg += '<rect x="0" y="0" width="400" height="400" fill="#fff" stroke="black" stroke-width="2"/>'
    svg += '<line x1="100" y1="0" x2="100" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="0" x2="200" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="300" x2="200" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="0" x2="300" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="100" x2="400" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="200" x2="100" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="200" x2="400" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="300" x2="400" y2="300" stroke="black" stroke-width="1"/>'
    boxes = {12: (0, 0), 1: (100, 0), 2: (200, 0), 3: (300, 0), 11: (0, 100), 4: (300, 100), 10: (0, 200), 5: (300, 200), 9: (0, 300), 8: (100, 300), 7: (200, 300), 6: (300, 300)}
    sign_occupants = {i: [] for i in range(1, 13)}
    P_SHORT = {PlanetName.SUN: "Su", PlanetName.MOON: "Mo", PlanetName.MARS: "Ma", PlanetName.MERCURY: "Me", PlanetName.JUPITER: "Ju", PlanetName.VENUS: "Ve", PlanetName.SATURN: "Sa", PlanetName.RAHU: "Ra", PlanetName.KETU: "Ke", PlanetName.ASCENDANT: "Asc"} if lang == "en" else {PlanetName.SUN: "சூ", PlanetName.MOON: "ச", PlanetName.MARS: "செ", PlanetName.MERCURY: "பு", PlanetName.JUPITER: "கு", PlanetName.VENUS: "சு", PlanetName.SATURN: "சனி", PlanetName.RAHU: "ரா", PlanetName.KETU: "கே", PlanetName.ASCENDANT: "ல"}
    if not is_navamsa:
        asc_sign = chart.ascendant.rasi_num
        sign_occupants[asc_sign].append((P_SHORT[PlanetName.ASCENDANT], format_deg(chart.ascendant.degree_in_rasi)))
        for p_name, p_data in chart.planets.items(): sign_occupants[p_data.rasi_num].append((P_SHORT[p_name], format_deg(p_data.degree_in_rasi)))
    else:
        asc_d9 = chart.ascendant.navamsa_rasi_num
        sign_occupants[asc_d9].append((P_SHORT[PlanetName.ASCENDANT], ""))
        for p_name, p_data in chart.planets.items(): sign_occupants[p_data.navamsa_rasi_num].append((P_SHORT[p_name], ""))
    for sign_num, (x, y) in boxes.items():
        sign_label = EN_SIGNS[sign_num-1] if lang == "en" else TA_SIGNS[sign_num-1]
        svg += f'<text x="{x+5}" y="{y+15}" font-size="10" font-family="Noto Sans Tamil" fill="#888">{sign_label}</text>'
        occupants = sign_occupants[sign_num]
        text_y = y + 35
        for occ, deg in occupants:
            svg += f'<text x="{x+5}" y="{text_y}" font-size="12" font-family="Noto Sans Tamil" font-weight="bold">{occ} {deg}</text>'
            text_y += 15
    svg += '</svg></div>'
    return svg

def build_html_report(chart: ChartData, lang: str = "en", bd=None) -> str:
    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    kb = {n["rule_id"]: n["text"] for n in narratives}
    def get_kb(rule_id, default=""): return kb.get(rule_id, default)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    P_NAME = EN_PLANETS if lang == "en" else TA_PLANETS
    S_NAME = EN_SIGNS if lang == "en" else TA_SIGNS
    def pl(p):
        if p is None: return ""
        if isinstance(p, str):
            try: p = PlanetName(p)
            except ValueError: pass
        res = P_NAME.get(p, str(p))
        if "PlanetName." in res: res = res.replace("PlanetName.", "")
        return res
    def sn(s): return S_NAME[s-1] if isinstance(s, int) else str(s)
    def calc_dignity(planet_pos):
        if planet_pos.name in [PlanetName.RAHU, PlanetName.KETU]: return "Neutral"
        lord = RASI_LORDS[planet_pos.rasi]; lord_pos = chart.planets[lord]; nat = NAISARGIKA_MAITRI[planet_pos.name][lord]; tat = get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num); pan = get_panchadha_maitri(nat, tat)
        return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)
    def get_sentence_variation(p_name, house, rasi_num, degree, nakshatra, pada, retro, dignity, v_seed):
        p_str = pl(p_name); s_str = sn(rasi_num)
        parts = [[f"Regarding {p_str},", f"For {p_str},", f"As for {p_str},", f"In the case of {p_str},", f"Looking at {p_str},", f"The planet {p_str}", f"{p_str}", f"Your {p_str}"], [f"occupies {s_str}", f"is in {s_str}", f"sits in {s_str}", f"resides in {s_str}", f"is located in {s_str}", f"dwells in {s_str}", f"is stationed in {s_str}", f"stays in {s_str}"], [f"at {degree}", f"exactly at {degree}", f"positioned at {degree}", f"at a longitude of {degree}", f"at {degree} of the sign", f"at {degree} within the sign"], [f"within House {house}.", f"in your {house} House.", f"in the {house} House.", f"(House {house}).", f"falling in House {house}.", f"situated in House {house}."], [f"It is in {nakshatra} nakshatra", f"Residing in {nakshatra}", f"It inhabits {nakshatra}", f"Found in {nakshatra}", f"Placed in {nakshatra}", f"Dwelling in {nakshatra}"], [f"(Pada {pada}),", f"(pada {pada}),", f"in the {pada} pada,", f"in pada {pada},"], [f"moving {retro}", f"with {retro} motion", f"currently {retro}", f"exhibiting {retro} movement"], [f"and holding {dignity} status.", f"possessing {dignity} dignity.", f"attaining {dignity} strength.", f"with {dignity} status.", f"and a {dignity} dignity."]]
        return " ".join([p[(v_seed + i * 31) % len(p)] for i, p in enumerate(parts)])
    def get_aspect_variation(aspects, v_seed):
        if not aspects:
            parts = [["It functions", "This placement works", "The energy operates", "This point exists", "The configuration acts", "The graha behaves", "The natal point acts", "The celestial body works", "The placement functions", "The specific point behaves", "The current energy works", "This planetary setup exists"], ["independently", "on its own", "without interference", "in a self-contained way", "without external aspects", "solitarily", "unbound by aspects", "uniquely", "distinctly", "separately", "autonomously", "freely"], ["as it receives", "receiving", "and is met with", "while lacking", "encountering", "hosting", "showing", "possessing", "maintaining", "demonstrating", "exhibiting", "carrying"], ["no major", "zero", "no significant", "hardly any", "no direct", "none of the", "absolutely no", "quite sparse", "no immediate", "not many", "a lack of", "minimal"], ["aspects.", "planetary gazes.", "incoming aspects.", "external influences.", "drishtis.", "planetary beams.", "aspected gazes.", "direct influences.", "celestial beams.", "outer gazes.", "major drishtis.", "strong aspects."]]
            return " ".join([p[(v_seed + i * 37) % len(p)] for i, p in enumerate(parts)])
        joined = ", ".join(aspects)
        parts = [["It is", "The point is", "This configuration is", "We see it is", "The graha is", "The location is", "This placement is", "Your position is", "The natal setup is", "This specific degree is", "The planetary point is", "The mentioned position is"], ["influenced by", "receiving aspects from", "watched by", "subject to gazes from", "affected by", "colored by", "impacted by", "modified by", "aspected by", "shined upon by", "touched by the gaze of", "under the influence of"], [joined + "."], ["This further", "This additionally", "This significantly", "This clearly", "This effectively", "This notably", "This deeply", "This essentially", "This fundamentally", "This primarily", "This arguably", "This certainly"], ["modifies", "colors", "shapes", "impacts", "influences", "alters", "tunes", "refines", "adjusts", "guides", "steers", "defines"], ["the results.", "the outcome.", "its manifestation.", "the vibrational tone.", "the final effect.", "the psychological layer.", "the natal experience.", "the dasha quality.", "the life theme.", "the behavioral pattern.", "the inner drive.", "the external event."]]
        return " ".join([p[(v_seed + i * 41) % len(p)] for i, p in enumerate(parts)])
    def build_paragraph(p_name, kb_prefix, section_idx):
        p_data = chart.planets.get(p_name)
        if not p_data: return ""
        house = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num); retro = "retrograde" if getattr(p_data, 'is_retrograde', False) else "direct"; degree = format_deg(p_data.degree_in_rasi); v_seed = sum(ord(c) * (i+1) for i, c in enumerate(kb_prefix + str(p_name))) + section_idx
        fact = get_sentence_variation(p_name, house, p_data.rasi_num, degree, p_data.nakshatra.nakshatra_name, p_data.nakshatra.pada, retro, calc_dignity(p_data), v_seed)
        aspects = []
        for a_name, a_data in chart.planets.items():
            if a_name != p_name and check_aspect(a_data, p_data.rasi_num):
                a_house = get_house_dist(a_data.rasi_num, chart.ascendant.rasi_num); aspects.append(f"{pl(a_name)} from House {a_house} ({format_deg(a_data.degree_in_rasi)})")
        seen_by = get_aspect_variation(aspects, v_seed); meaning = get_kb(f"{kb_prefix}_{p_name.name}", f"This placement indicates a specific karmic and psychological pattern that influences your approach to {p_name.name} related matters.")
        t_parts = [["Significant", "Key", "Notable", "Life-changing", "Observable", "The primary"], ["results", "effects", "outcomes", "events", "promises", "manifestations"], ["of this", "tied to this", "linked to this", "from this"], ["celestial", "planetary", "astrological", "cosmic"], ["setup", "signature", "configuration", "placement"], ["unfold", "mature", "activate", "appear", "trigger"], ["during the", "throughout the", "within the"], [f"{pl(p_name)} periods.", f"{pl(p_name)} dasha cycles.", f"timeframe of {pl(p_name)}."]]
        timing = " ".join([p[(v_seed + i * 17) % len(p)] for i, p in enumerate(t_parts)])
        p_parts = [["We suggest", "It is helpful to", "Consider", "One may", "Traditional wisdom suggests"], ["fostering", "developing", "bringing", "focusing", "maintaining"], ["awareness", "patience", "discipline", "conscious intent"], ["toward", "on", "regarding"], [f"House {house} themes.", f"the affairs of your {house} House.", f"matters of the {house} House."]]
        practice = " ".join([p[(v_seed + i * 19) % len(p)] for i, p in enumerate(p_parts)])
        return f"<div style='margin-bottom: 15px; border-left: 3px solid #ccc; padding-left: 10px;'><p data-rule-id='{kb_prefix}_{p_name.name}'>{fact} {seen_by} {meaning} {timing} {practice}</p></div>"

    html = f"""<!DOCTYPE html>
    <html lang="{lang}"><head><meta charset="UTF-8"><style>@font-face {{ font-family: 'Noto Sans Tamil'; src: url('file://{font_path}') format('truetype'); }}
    body {{ font-family: 'Noto Sans Tamil', 'Inter', sans-serif; margin: 40px; line-height: 1.6; color: #333; }}
    h1 {{ text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; }}
    h2 {{ color: #1a1a1a; border-left: 5px solid #1a1a1a; padding-left: 10px; margin-top: 30px; }}
    .section {{ margin-bottom: 40px; page-break-after: always; }}
    table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
    th, td {{ border: 1px solid #000; padding: 8px; text-align: left; }}
    th {{ background-color: #f2f2f2; }}
    .red {{ color: red; font-weight: bold; }} .green {{ color: green; font-weight: bold; }} .amber {{ color: orange; font-weight: bold; }}
    </style></head><body>
    <div class="section"><h1>Jyotish Cosmos Report (ஜோதிட பிரபஞ்சம்)</h1>
    <p><i>Disclaimer: This is a reflective and educational tool designed to help you understand traditional Vedic astrology concepts. It is not medical, legal, financial, or psychological advice. Astrology is a belief-based framework.</i></p>
    <h2>1. User details</h2>
    <table style="width: auto;">
    <tr><td><strong>Name:</strong></td><td>{bd.name if bd else 'Unknown'}</td></tr>
    <tr><td><strong>Gender:</strong></td><td>{bd.gender.value if bd else 'Unknown'}</td></tr>
    <tr><td><strong>Date of Birth:</strong></td><td>{f'{bd.year}-{bd.month:02d}-{bd.day:02d}' if bd else 'Unknown'}</td></tr>
    <tr><td><strong>Time of Birth:</strong></td><td>{f'{bd.hour:02d}:{bd.minute:02d}' if bd else 'Unknown'}</td></tr>
    <tr><td><strong>Place of Birth:</strong></td><td>{getattr(bd, 'place', 'Unknown') if bd else 'Unknown'}</td></tr>
    <tr><td><strong>Timezone Offset:</strong></td><td>{chart.tz_str} ({chart.tz_offset_hours} hours from UTC)</td></tr>
    <tr><td><strong>Julian Day (UT):</strong></td><td>{chart.julian_day_ut:.6f}</td></tr>
    <tr><td><strong>Ayanamsa:</strong></td><td>Lahiri ({format_deg(chart.ayanamsa)})</td></tr>
    </table>
    <p><strong>Astro-Psychological Summary:</strong></p>
    <ul><li><strong>Lagna (Ascendant) in {sn(chart.ascendant.rasi_num)}:</strong> This represents your physical body and core self.</li>
    <li><strong>Moon in {sn(chart.planets[PlanetName.MOON].rasi_num)} ({chart.planets[PlanetName.MOON].nakshatra.nakshatra_name} Nakshatra):</strong> Governs your mind and emotions.</li>
    <li><strong>Sun in {sn(chart.planets[PlanetName.SUN].rasi_num)}:</strong> Represents your soul and core identity.</li></ul>
    <p>The <strong>Julian Day</strong> is used for precise orbital calculations. The <strong>Ayanamsa</strong> (Lahiri) ensures sidereal accuracy as per South Indian tradition.</p></div>
    <div class="section"><h2>2. Charts</h2>
    <p>The South Indian format presents signs clockwise starting from Aries (top left second box).</p>
    {generate_svg_chart(chart, "Rasi Chart (D1)", False, lang)}<br/>
    {generate_svg_chart(chart, "Navamsa Chart (D9)", True, lang)}
    <h3>House Analysis</h3>
    <p>Each house represents an area of life. Below are occupied houses in your chart.</p>"""
    for h in range(1, 13):
        occupants = [p_name for p_name, p_data in chart.planets.items() if get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num) == h]
        if occupants:
            occ_str = ", ".join([pl(p) for p in occupants]); html += f"<h4>House {h} ({sn(get_house_sign(chart.ascendant.rasi_num, h))})</h4>"
            html += f"<p>This house is occupied by {occ_str}. {get_kb(f'KB_HOUSE_OCC_{h}', 'The presence of these planets here activates specific life lessons.')}</p>"
            for p in occupants: html += build_paragraph(p, "KB_HOUSE_DETAIL", h)
    html += """</div><div class="section"><h2>3. Prasna (Horary Astrology)</h2>
    <p>Prasna captures the celestial energy of a specific moment/question.</p>"""
    prasna = evaluate_prasna(chart, 1)
    html += f"<p>Lagna Lord ({pl(prasna['lagna_lord'])}) and House Lord ({pl(prasna['karya_lord'])}).</p><p><strong>Verdict:</strong> {prasna['outcome']}</p><ul>"
    for r in prasna['reasons']: html += f"<li>{r}</li>"
    html += """</ul><p>A 'Yes' requires strong connections; 'Delayed' suggests obstacles; 'No' suggests non-supportive alignment.</p></div>
    <div class="section"><h2>4. Planet Positions</h2><table><tr><th>Planet</th><th>Degree</th><th>Rasi</th><th>Rasi Lord</th><th>House</th><th>Nakshatra</th><th>Pada</th><th>Nak. Lord</th><th>Retro</th><th>Dignity</th></tr>"""
    for p_name, p_data in chart.planets.items():
        house = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num); r_lord = RASI_LORDS[p_data.rasi]; dig = calc_dignity(p_data); retro = "Yes" if getattr(p_data, 'is_retrograde', False) else "No"
        html += f"<tr><td>{pl(p_name)}</td><td>{format_deg(p_data.degree_in_rasi)}</td><td>{sn(p_data.rasi_num)}</td><td>{pl(r_lord)}</td><td>{house}</td><td>{p_data.nakshatra.nakshatra_name}</td><td>{p_data.nakshatra.pada}</td><td>{pl(p_data.nakshatra.lord)}</td><td>{retro}</td><td>{dig}</td></tr>"
    html += """</table><h3>Planetary Deep-Dive</h3>"""
    for idx, p_name in enumerate(chart.planets): html += f"<h4>{pl(p_name)}</h4>" + build_paragraph(p_name, "KB_PLANET_ANALYSIS", 20 + idx)
    html += """</div><div class="section"><h2>5. Dasha-Bhukti (Life Timeline)</h2>
    <p>The Vimshottari Dasha system maps life events over 120 years.</p>"""
    import datetime; now = datetime.datetime.now(); moon_nak = chart.planets[PlanetName.MOON].nakshatra; dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut); roles = get_functional_roles(chart.ascendant.rasi_num)
    def get_md_roles(p):
        r = []; 
        if p in roles["Yogakarakas"]: r.append("Yogakaraka")
        if p in roles["Marakas"]: r.append("Maraka")
        if p == roles["Badhakesh"]: r.append("Badhaka")
        return r
    for md in dashas:
        html += f"<h3 style='background-color: #eee; padding: 5px;'>Mahadasha: {pl(md.lord)} ({md.start_date} to {md.end_date})</h3>\n"
        if not hasattr(md, 'sub_periods') or not md.sub_periods: continue
        html += "<table><tr><th>Antardasha</th><th>Dates</th><th>Vibrational Score</th><th>Reason</th></tr>"
        for ad in md.sub_periods:
            md_p = chart.planets[md.lord]; ad_p = chart.planets[ad.lord]; nat = NAISARGIKA_MAITRI[md.lord].get(ad.lord, "Neutral"); tat = get_tatkalika_maitri(md_p.rasi_num, ad_p.rasi_num); rel = get_panchadha_maitri(nat, tat)
            score = compute_timing_score(md.lord, ad.lord, get_md_roles(md.lord), get_md_roles(ad.lord), calc_dignity(md_p), calc_dignity(ad_p), get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num), get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), rel)
            color = get_period_color(score)
            def get_varied_reason(score, md_lord, ad_lord, ad_roles, ad_start):
                v_salt = sum(ord(c) * (i+1) for i, c in enumerate(str(md_lord) + str(ad_lord) + str(ad_start))) + score
                if score >= 3: parts = [["Harmony", "Balance", "Flow", "Synergy", "Alignment", "Concord", "Resonance"], ["between", "of", "linking", "connecting", "uniting", "binding", "joining"], [pl(md_lord), "the major lord", "the period ruler", "the current dasha lord", "the main graha"], ["and", "with", "alongside", "in tandem with"], [pl(ad_lord), "the sub-lord", "the active planet", "the minor ruler", "the bhukti lord"], ["is excellent.", "brings progress.", "is highly supportive.", "is auspicious.", "is beneficial.", "promotes growth."]]
                elif score <= -2: parts = [["Friction", "Tension", "Challenge", "Karmic weight", "Resistance", "Pressure", "Obstacle"], ["characterizes the", "is seen in the", "marks the", "defines the", "shapes this", "colors the"], [pl(md_lord), "major period", "ruling cycle", "dasha window", "timeframe"], ["relative to", "interacting with", "competing with", "straining against"], [pl(ad_lord), "the sub-period", "the sub-lord", "the bhukti lord", "the minor planet"], ["now.", "at this time.", "currently.", "in this phase.", "for now.", "today."]]
                else: parts = [["Steady", "Moderate", "Neutral", "Balanced", "Stable", "Consistent", "Ordinary"], ["energy", "vibration", "output", "manifestation", "quality", "tone", "atmosphere"], ["from", "due to", "resulting from", "caused by", "arising from"], [pl(md_lord), "the dasha lord", "the primary ruler", "the main influence"], ["and", "with", "coupled with", "combined with"], [pl(ad_lord), "is observed.", "continues.", "is present.", "is felt.", "is noted.", "persists."]]
                res = " ".join([p[v_salt % len(p)] for p in parts])
                if "Yogakaraka" in ad_roles: res += " " + " ".join([p[(v_salt+1) % len(p)] for p in [[pl(ad_lord), "The sub-lord", "This planet", "The bhukti ruler"], ["acts as", "functions as", "serves as", "operates as", "manifests as"], ["a Yogakaraka", "a fortune-bringer", "a powerful ally", "a source of luck"], ["for your", "in this", "within your"], ["specific Lagna.", "unique chart.", "life path.", "destiny."]]])
                elif "Maraka" in ad_roles: res += " " + " ".join([p[(v_salt+2) % len(p)] for p in [[pl(ad_lord), "The planet", "The active sub-lord", "The bhukti lord"], ["carries", "holds", "manifests", "brings", "exhibits"], ["Maraka", "heavy", "transformative", "intense"], ["influences", "energies", "vibrations", "lessons"], ["at present.", "in this cycle.", "currently.", "now."]]])
                return res
            reason = get_varied_reason(score, md.lord, ad.lord, ad_lord_roles, ad.start_date); is_current = False
            try:
                start_y = int(ad.start_date.split("-")[0]); end_y = int(ad.end_date.split("-")[0])
                if start_y <= now.year <= end_y: is_current = True
            except: pass
            row_style = "style='background-color: #ffffcc;'" if is_current else ""
            html += f"<tr {row_style}><td>{pl(ad.lord)}{' (Current)' if is_current else ''}</td><td>{ad.start_date} to {ad.end_date}</td><td class='{color.lower()}'>{score} ({color})</td><td>{reason}</td></tr>"
            show_pd = False
            try:
                if end_y >= now.year and (start_y <= now.year + 2): show_pd = True
            except: pass
            if show_pd and hasattr(ad, 'sub_periods') and ad.sub_periods:
                html += "<tr><td colspan='4' style='font-size: 0.9em; padding-left: 20px;'><p><strong>Pratyantardasha:</strong></p><ul style='column-count: 2;'>"
                for pd in ad.sub_periods: html += f"<li>{pl(pd.lord)}: {pd.start_date} to {pd.end_date}</li>"
                html += "</ul></td></tr>"
        html += "</table>\n"
    html += """</div><div class="section"><h2>6. 7 Chara Karakas</h2><p>Soul-level lessons based on planetary degrees.</p>"""
    ck = get_chara_karakas(chart.planets)
    for karaka, p_name in ck.items():
        if p_name: html += f"<h3>{karaka} ({pl(p_name)})</h3>" + build_paragraph(p_name, "KB_CHARA_" + karaka.upper(), 0)
    html += """</div><div class="section"><h2>7. Sthira Karakas</h2><p>Fixed significators for specific life roles.</p>"""
    for idx, p_name in enumerate([PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]):
        html += f"<h3>{pl(p_name)}</h3>" + build_paragraph(p_name, "KB_STHIRA", 1 + idx)
    html += """</div><div class="section"><h2>8. Functional roles</h2><p>Lagna-specific favorable or challenging roles.</p>"""
    for idx, p_name in enumerate([PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]):
        html += f"<h3>{pl(p_name)}</h3>" + build_paragraph(p_name, "KB_ROLE", 2 + idx)
    html += """</div><div class="section"><h2>9. Bhava Karakas</h2><p>Natural significators of the 12 houses.</p>"""
    for idx, p_name in enumerate(chart.planets):
        html += f"<h3>{pl(p_name)}</h3>" + build_paragraph(p_name, "KB_PLANET_IN_HOUSE", 3 + idx)
    html += """</div><div class="section"><h2>10. Karmic & Subconscious drivers</h2><p>The Rahu/Ketu axis indicates your karmic growth areas.</p>"""
    html += f"<h3>{pl(PlanetName.RAHU)}</h3>" + build_paragraph(PlanetName.RAHU, "KB_KARMIC", 4)
    html += f"<h3>{pl(PlanetName.KETU)}</h3>" + build_paragraph(PlanetName.KETU, "KB_KARMIC", 5)
    html += """</div><div class="section"><h2>11. Life-area forecasts</h2><p>Forecast for the next 15 years.</p>"""
    area_defs = {"Career": {"houses": [10, 1], "planets": [PlanetName.SUN, PlanetName.SATURN]}, "Business": {"houses": [7, 10, 11], "planets": [PlanetName.MERCURY]}, "Love & Relationships": {"houses": [5, 7], "planets": [PlanetName.VENUS]}, "Family & Home": {"houses": [2, 4], "planets": [PlanetName.MOON]}, "Travel & Foreign Lands": {"houses": [3, 9, 12], "planets": [PlanetName.RAHU]}, "Spiritual Path": {"houses": [9, 12], "planets": [PlanetName.JUPITER, PlanetName.KETU]}}
    for area, defs in area_defs.items():
        html += f"<h3>{area}</h3>"
        rel_planets = defs["planets"]; html += f"<p>For {area.lower()}, we look at Houses {', '.join(map(str, defs['houses']))} and {', '.join([pl(p) for p in rel_planets])}.</p>"
        windows = []
        for md in dashas:
            try: md_y = int(md.start_date.split("-")[0])
            except: continue
            if md_y > now.year + 15: continue
            for ad in md.sub_periods:
                try: ad_start_y = int(ad.start_date.split("-")[0]); ad_end_y = int(ad.end_date.split("-")[0])
                except: continue
                if ad_end_y < now.year: continue
                if ad_start_y > now.year + 15: continue
                is_relevant = (md.lord in rel_planets or ad.lord in rel_planets)
                md_p = chart.planets[md.lord]; ad_p = chart.planets[ad.lord]; nat = NAISARGIKA_MAITRI[md.lord].get(ad.lord, "Neutral"); tat = get_tatkalika_maitri(md_p.rasi_num, ad_p.rasi_num); rel = get_panchadha_maitri(nat, tat)
                score = compute_timing_score(md.lord, ad.lord, get_md_roles(md.lord), get_md_roles(ad.lord), calc_dignity(md_p), calc_dignity(ad_p), get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num), get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), rel)
                color = get_period_color(score); guidance = {"GREEN": ["Push forward.", "Take calculated risks.", "An ideal time for action.", "Expand your horizons.", "Confidence will pay off.", "Seize the day.", "Move with purpose.", "Growth is indicated.", "A time to shine.", "Advance your goals."], "AMBER": ["Proceed with caution.", "Maintain steady effort.", "Consolidate your gains.", "Plan for the future.", "Stay consistent.", "Avoid major leaps.", "Keep a steady pace.", "Observe and wait.", "Stabilize your position.", "Maintain balance."], "RED": ["Slow down and reflect.", "Avoid impulsive moves.", "Focus on introspection.", "Conserve your energy.", "Be patient with delays.", "Wait for better timing.", "A time for rest.", "Seek inner clarity.", "Avoid heavy commitments.", "Stay grounded."]}
                v_salt_g = ord(ad.start_date[-1]) + ord(ad.end_date[-1]) + ord(area[0]); g_str = guidance[color][v_salt_g % len(guidance[color])]
                if is_relevant or color != "AMBER": windows.append((ad.start_date, ad.end_date, color, f"{pl(md.lord)} - {pl(ad.lord)} period", g_str))
        if windows:
            html += "<ul>"
            for start, end, color, reason, g_str in windows[:10]: html += f"<li><span class='{color.lower()}'><strong>{color}</strong></span>: {start} to {end} ({reason}). Guidance: {g_str}</li>"
            html += "</ul>"
        else: html += "<p>A stable energy is indicated.</p>"
    html += """</div><div class="section"><h2>Appendix: Glossary & Methodology</h2>
    <p>Calculations rely on Swiss Ephemeris (Lahiri, Mean Node). 365.2425-day year used for dashas.</p></div></body></html>"""
    return html
