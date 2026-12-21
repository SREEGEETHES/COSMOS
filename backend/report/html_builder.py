import os
from backend.engine.models import ChartData
from backend.engine.narrative import RuleEngine
from backend.engine.roles import get_functional_roles
from backend.engine.astrology import get_chara_karakas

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
                    <td>{p_data.rasi_num}</td>
                    <td>{p_data.nakshatra.nakshatra_name}</td>
                </tr>
"""
    
    html += """
            </table>
        </div>
        
        <div class="section">
            <h2>5. Dasha-Bhukti</h2>
            <p>Vimshottari Dasha periods with GREEN/AMBER/RED timing scores will be listed here.</p>
        </div>
        
        <div class="section">
            <h2>6. 7 Chara Karakas</h2>
            <p>Chara Karakas readings based on Jaimini sutras.</p>
    """
    
    # Adding rule-based narratives for chara karakas
    for item in narratives:
        if "KB_CHARA_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n"
            
    html += """
        </div>
        
        <div class="section">
            <h2>7. Sthira Karakas</h2>
            <p>Placement and psychological patterns.</p>
        </div>
        
        <div class="section">
            <h2>8. Functional roles</h2>
            <p>Subha, Papa, Yogakaraka, Maraka, Badhaka roles.</p>
    """
    for item in narratives:
        if "KB_ROLE_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>9. Bhava Karakas</h2>
            <p>Planets, character, how it reflects in life.</p>
    """
    for item in narratives:
        if "KB_PLANET_IN_HOUSE_" in item.get('rule_id', ''):
            html += f"<p data-rule-id='{item['rule_id']}'>{item['text']}</p>\n"

    html += """
        </div>
        
        <div class="section">
            <h2>10. Karmic & Subconscious drivers</h2>
            <p>Rahu/Ketu axis, Atmakaraka, Moon nakshatra, and remedies.</p>
        </div>
        
        <div class="section">
            <h2>11. Life-area forecasts</h2>
            <p>Career, business, love, family, travel, spiritual windows.</p>
        </div>
        
    </body>
    </html>
    """
    
    return html
