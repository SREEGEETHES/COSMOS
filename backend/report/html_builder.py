import os
from backend.engine.models import ChartData
from backend.engine.narrative import RuleEngine

def build_html_report(chart: ChartData, lang: str = "en") -> str:
    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    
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
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ border: 1px solid #000; padding: 8px; text-align: left; }}
        </style>
    </head>
    <body>
        <h1>Jyotish Cosmos Report</h1>
        <p><i>Disclaimer: This is a reflective/educational tool; not medical, legal, or financial advice; astrology is a belief-based framework.</i></p>

        <div class="section">
            <h2>1. User details</h2>
            <p>Julian Day UT: {chart.julian_day_ut}</p>
            <p>Ayanamsa: Lahiri</p>
        </div>
        
        <div class="section">
            <h2>2. Charts</h2>
            <p>South Indian Rasi chart and Navamsa chart visually represented here.</p>
        </div>
        
        <div class="section">
            <h2>3. Prasna</h2>
            <p>Prasna reading based on horary principles.</p>
        </div>
        
        <div class="section">
            <h2>4. Planet Positions</h2>
            <table>
                <tr>
                    <th>Planet</th><th>Degree</th><th>Rasi</th><th>Nakshatra</th>
                </tr>
"""
    for p_name, p_data in chart.planets.items():
        html += f"""
                <tr>
                    <td>{p_name}</td>
                    <td>{p_data.norm_degree:.2f}°</td>
                    <td>{p_data.rasi.value}</td>
                    <td>{p_data.nakshatra.nakshatra_name} (Pada {p_data.nakshatra.pada})</td>
                </tr>
"""
    
    html += """
            </table>
            <p>The placement of each planet reveals specific psychological traits and life themes. By understanding its position in the respective sign and its connection to the nakshatra, you can gain deeper insight into this area of your life. Furthermore, this position sets the foundation for its dignity and functional role, which heavily influence the outcomes during its dasha and antardasha periods.</p>
        </div>
        
        <div class="section">
            <h2>5. Dasha-Bhukti</h2>
"""
    from backend.engine.dasha import calculate_vimshottari
    from backend.engine.timing import compute_timing_score, get_period_color
    from backend.engine.roles import get_functional_roles
    from backend.engine.dignity import get_dignity
    from backend.engine.astrology import get_tatkalika_maitri, get_panchadha_maitri, NAISARGIKA_MAITRI
    from backend.engine.roles import RASI_LORDS
    
    moon_nak = chart.planets["Moon"].nakshatra
    dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut)
    roles = get_functional_roles(chart.ascendant.rasi_num)
    
    def calc_dignity(planet_pos):
        if planet_pos.name in ["Rahu", "Ketu"]: return "Neutral"
        lord = RASI_LORDS[planet_pos.rasi]
        if lord == planet_pos.name:
            return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, "Neutral")
        lord_pos = chart.planets[lord]
        nat = NAISARGIKA_MAITRI[planet_pos.name][lord]
        tat = get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num)
        pan = get_panchadha_maitri(nat, tat)
        return get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)

    for md in dashas:
        html += f"<h3>Mahadasha: {md.lord} ({md.start_date} to {md.end_date})</h3>\n"
        if not hasattr(md, 'sub_periods') or not md.sub_periods:
            continue
        for ad in md.sub_periods:
            md_lord_roles = []
            ad_lord_roles = []
            if md.lord in roles["Yogakarakas"]: md_lord_roles.append("Yogakaraka")
            if ad.lord in roles["Yogakarakas"]: ad_lord_roles.append("Yogakaraka")
            if md.lord in roles["Marakas"]: md_lord_roles.append("Maraka")
            if ad.lord in roles["Marakas"]: ad_lord_roles.append("Maraka")
            if md.lord == roles["Badhakesh"]: md_lord_roles.append("Badhaka")
            if ad.lord == roles["Badhakesh"]: ad_lord_roles.append("Badhaka")
            
            md_p = chart.planets[md.lord]
            ad_p = chart.planets[ad.lord]
            
            score = compute_timing_score(
                md_lord=md.lord,
                ad_lord=ad.lord,
                md_lord_roles=md_lord_roles,
                ad_lord_roles=ad_lord_roles,
                md_lord_dignity=calc_dignity(md_p),
                ad_lord_dignity=calc_dignity(ad_p),
                md_lord_house=(md_p.rasi_num - chart.ascendant.rasi_num + 1) if md_p.rasi_num >= chart.ascendant.rasi_num else (md_p.rasi_num - chart.ascendant.rasi_num + 13),
                ad_lord_house=(ad_p.rasi_num - chart.ascendant.rasi_num + 1) if ad_p.rasi_num >= chart.ascendant.rasi_num else (ad_p.rasi_num - chart.ascendant.rasi_num + 13),
                md_ad_relationship="Neutral"
            )
            color = get_period_color(score)
            html += f"<p><b>Antardasha: {ad.lord}</b> ({ad.start_date} to {ad.end_date}) - Score: {score} [{color}]</p>\n"
            if hasattr(ad, 'sub_periods') and ad.sub_periods:
                html += "<ul>\n"
                for pd in ad.sub_periods:
                    html += f"<li>PD: {pd.lord} ({pd.start_date} to {pd.end_date}) - Represents transient events and fast-moving daily fluctuations. Observe the transits of {pd.lord} in the sky right now, as they will act as a trigger for these events.</li>\n"
                html += "</ul>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>6. 7 Chara Karakas</h2>
    """
    
    for item in narratives:
        if "KB_CHARA_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"
            
    html += """
        </div>
        
        <div class="section">
            <h2>7. Sthira Karakas</h2>
    """
    for item in narratives:
        if "KB_STHIRA_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"
    if not any("KB_STHIRA_" in item.get('rule_id', '') for item in narratives):
        html += "<p data-rule-id='KB_STHIRA_DEFAULT'>Sthira karakas reading.</p>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>8. Functional roles</h2>
    """
    for item in narratives:
        if "KB_ROLE_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>9. Bhava Karakas</h2>
    """
    for item in narratives:
        if "KB_PLANET_IN_HOUSE_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>10. Karmic & Subconscious drivers</h2>
    """
    for item in narratives:
        if "KB_KARMIC_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"
    if not any("KB_KARMIC_" in item.get('rule_id', '') for item in narratives):
        html += "<p data-rule-id='KB_KARMIC_DEFAULT'>Rahu/Ketu axis, Atmakaraka, Moon nakshatra, and remedies.</p>\n"
        
    html += """
        </div>
        
        <div class="section">
            <h2>11. Life-area forecasts</h2>
    """
    for item in narratives:
        if "KB_LIFE_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n<p>This placement indicates a significant theme in your life. The energy of this configuration will manifest most strongly during the Dasha or Antardasha of the involved planets. It is recommended to observe how these themes play out in your daily experiences and relationships.</p>\n<p>Furthermore, the aspects received by these planets will modify the outcome. Benefic aspects will smooth out the challenges, while malefic aspects may require more conscious effort and awareness to navigate successfully.</p>\n"
    if not any("KB_LIFE_" in item.get('rule_id', '') for item in narratives):
        html += "<p data-rule-id='KB_LIFE_DEFAULT'>Career, business, love, family, travel, spiritual windows.</p>\n"
        
    html += """
        </div>
        
    </body>
    </html>
    """
    return html
